import os
import uuid
import math
import json
import asyncio
import base64
import shutil
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict
from collections import defaultdict

import bcrypt
import jwt
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends, Header, Request, WebSocket, WebSocketDisconnect, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from sqlalchemy import select, update, delete, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

load_dotenv(Path(__file__).parent / '.env')

from database import get_db, engine
from models import (
    Base, User, Request as HelpRequest, Offer, ChatMessage,
    Subscription, PaymentTransaction, Donation, PAYMENT_PLANS, TRANSACTION_FEE_PERCENT,
    JAMAICA_PARISHES, VolunteerStats, POINT_VALUES, BADGES, LEVEL_THRESHOLDS, VolunteerLocation, Review,
    REQUEST_CATEGORIES, URGENCY_LEVELS,
    Conversation, Message, VolunteerAvailability, BackgroundCheck, EmailVerification
)
from email_service import (
    send_welcome_email,
    send_password_reset_email,
    send_help_request_notification,
    send_offer_notification,
    send_email_verification,
    send_new_message_notification
)
from security import (
    rate_limiter, check_rate_limit, get_client_ip,
    sanitize_input, sanitize_html, validate_email, validate_uuid,
    validate_password_strength, brute_force_protection,
    add_security_headers, SECURITY_HEADERS, log_security_event
)

# Configure security logging
logging.basicConfig(level=logging.INFO)
security_logger = logging.getLogger('security')

app = FastAPI(title="Jamaica Care API")

# Security middleware for headers
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """Add security headers and perform security checks"""
    # Check for blocked IPs (brute force protection)
    client_ip = get_client_ip(request)
    
    # Rate limiting for auth endpoints
    if '/auth/' in request.url.path:
        if brute_force_protection.is_blocked(client_ip):
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many failed attempts. Please try again later."}
            )
    
    response = await call_next(request)
    
    # Add security headers
    for header, value in SECURITY_HEADERS.items():
        response.headers[header] = value
    
    return response

from fastapi.responses import JSONResponse

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

JWT_SECRET = os.environ.get('JWT_SECRET', 'jamaicacare_secret')
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')
STRIPE_API_KEY = os.environ.get('STRIPE_API_KEY')
PAYPAL_CLIENT_ID = os.environ.get('PAYPAL_CLIENT_ID')
PAYPAL_SECRET = os.environ.get('PAYPAL_SECRET')

# VAPID keys for Web Push Notifications
# Generate new keys: from pywebpush import generate_vapid_keys; print(generate_vapid_keys())
VAPID_PRIVATE_KEY = os.environ.get('VAPID_PRIVATE_KEY', 'your-private-key')
VAPID_PUBLIC_KEY = os.environ.get('VAPID_PUBLIC_KEY', 'BEl62iUYgUivxIkv69yViEuiBIa-Ib9-SkvMeAtA3LFgDzkrxZJjSgSnfckjBJuBkr3qBUYIHBQFLXYp5Nksh8U')
VAPID_CLAIMS = {"sub": "mailto:admin@jamaicacare.com"}

# In-memory storage for push subscriptions (use database in production)
push_subscriptions: Dict[str, dict] = {}

# ============== Push Notification Service ==============
async def send_push_notification(user_id: str, title: str, body: str, data: dict = None):
    """Send push notification to a user"""
    try:
        from pywebpush import webpush, WebPushException
        
        if user_id not in push_subscriptions:
            return False
        
        subscription = push_subscriptions[user_id]
        
        payload = json.dumps({
            "title": title,
            "body": body,
            "icon": "/assets/icons/icon-192x192.png",
            "badge": "/assets/icons/icon-72x72.png",
            "data": data or {}
        })
        
        webpush(
            subscription_info=subscription,
            data=payload,
            vapid_private_key=VAPID_PRIVATE_KEY,
            vapid_claims=VAPID_CLAIMS
        )
        return True
    except Exception as e:
        print(f"Push notification failed: {e}")
        return False

async def notify_volunteers_new_request(request_data: dict, parish: str, db: AsyncSession):
    """Notify all volunteers in a parish about a new help request"""
    result = await db.execute(
        select(User).where(
            User.role == 'volunteer',
            User.parish == parish,
            User.is_active == True
        )
    )
    volunteers = result.scalars().all()
    
    for volunteer in volunteers:
        # Send WebSocket notification
        await manager.send_to_user(volunteer.id, {
            "type": "new_request",
            "data": request_data
        })
        
        # Send push notification
        await send_push_notification(
            volunteer.id,
            "New Help Request!",
            f"Someone in {parish} needs help: {request_data.get('title', 'New request')}",
            {"type": "new_request", "request_id": request_data.get('id')}
        )

async def notify_user_volunteer_response(user_id: str, volunteer_name: str, request_title: str, status: str):
    """Notify user when a volunteer responds to their request"""
    # Send WebSocket notification
    await manager.send_to_user(user_id, {
        "type": "volunteer_response",
        "data": {
            "volunteer_name": volunteer_name,
            "request_title": request_title,
            "status": status
        }
    })
    
    # Send push notification
    if status == 'accepted':
        title = "Volunteer Accepted!"
        body = f"{volunteer_name} has accepted your request: {request_title}"
    else:
        title = "Offer Update"
        body = f"{volunteer_name} updated their offer for: {request_title}"
    
    await send_push_notification(
        user_id,
        title,
        body,
        {"type": "volunteer_response", "status": status}
    )

# ============== WebSocket Connection Manager ==============
class ConnectionManager:
    """Manages WebSocket connections for real-time notifications"""
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = defaultdict(list)

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_to_user(self, user_id: str, message: dict):
        """Send notification to a specific user"""
        if user_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            for conn in disconnected:
                self.disconnect(conn, user_id)

    async def send_to_parish(self, parish: str, message: dict, db: AsyncSession):
        """Send notification to all users in a parish"""
        result = await db.execute(select(User.id).where(User.parish == parish, User.is_active == True))
        user_ids = [row[0] for row in result.fetchall()]
        for user_id in user_ids:
            await self.send_to_user(user_id, message)

    async def broadcast(self, message: dict):
        """Broadcast to all connected users"""
        for user_id, connections in self.active_connections.items():
            for connection in connections:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass

manager = ConnectionManager()

# Pydantic Models
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: Optional[str] = 'user'
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    is_premium: Optional[bool] = False
    is_verified: Optional[bool] = False
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class TokenResponse(BaseModel):
    token: str
    user: UserResponse

class RequestCreate(BaseModel):
    title: str
    description: str
    budget: Optional[float] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    category: Optional[str] = None  # medical, transport, shopping, companionship, household, financial, education, other
    urgency: Optional[str] = 'medium'  # low, medium, high, critical

class RequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    budget: Optional[float] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    category: Optional[str] = None
    urgency: Optional[str] = None

class OfferCreate(BaseModel):
    request_id: str
    message: Optional[str] = None

class OfferUpdate(BaseModel):
    status: Optional[str] = None
    message: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    messages: Optional[List[dict]] = None
    session_id: Optional[str] = None

class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ForgotPasswordRequest(BaseModel):
    email: EmailStr
    phone: str

class ResetPasswordRequest(BaseModel):
    password: str

# Payment Models
class PaymentInitRequest(BaseModel):
    plan_id: str
    provider: str  # stripe, paypal
    origin_url: str

class DonationRequest(BaseModel):
    amount: Optional[float] = None
    plan_id: Optional[str] = None
    donor_name: Optional[str] = None
    donor_email: Optional[str] = None
    message: Optional[str] = None
    is_anonymous: Optional[bool] = False
    provider: str
    origin_url: str

class FeatureRequestPayment(BaseModel):
    request_id: str
    provider: str
    origin_url: str

# Helper functions
def create_token(user_id: str, role: str) -> str:
    payload = {
        'id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(days=1)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(authorization: Optional[str] = Header(None), db: AsyncSession = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.split(' ')[1]
    payload = verify_token(token)
    
    result = await db.execute(select(User).where(User.id == payload['id']))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    return user

async def get_optional_user(authorization: Optional[str] = Header(None), db: AsyncSession = Depends(get_db)) -> Optional[User]:
    if not authorization or not authorization.startswith('Bearer '):
        return None
    try:
        token = authorization.split(' ')[1]
        payload = verify_token(token)
        result = await db.execute(select(User).where(User.id == payload['id']))
        return result.scalar_one_or_none()
    except:
        return None

async def check_user_premium(user_id: str, db: AsyncSession) -> bool:
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == 'active'
        )
    )
    sub = result.scalar_one_or_none()
    return sub is not None

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# Startup event
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Create uploads directory if it doesn't exist
    uploads_dir = Path(__file__).parent / "uploads" / "avatars"
    uploads_dir.mkdir(parents=True, exist_ok=True)

# Mount static files for uploads
UPLOADS_DIR = Path(__file__).parent / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/api/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Health check
@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

# ============== PUSH NOTIFICATION ENDPOINTS ==============

class PushSubscriptionData(BaseModel):
    subscription: dict

class PushUnsubscribeData(BaseModel):
    endpoint: str

@app.post("/api/push/subscribe")
async def subscribe_push(
    data: PushSubscriptionData,
    current_user: User = Depends(get_current_user)
):
    """Subscribe to push notifications"""
    push_subscriptions[current_user.id] = data.subscription
    return {"success": True, "message": "Subscribed to push notifications"}

@app.post("/api/push/unsubscribe")
async def unsubscribe_push(
    data: PushUnsubscribeData,
    current_user: User = Depends(get_current_user)
):
    """Unsubscribe from push notifications"""
    if current_user.id in push_subscriptions:
        del push_subscriptions[current_user.id]
    return {"success": True, "message": "Unsubscribed from push notifications"}

@app.get("/api/push/vapid-public-key")
async def get_vapid_public_key():
    """Get VAPID public key for push subscription"""
    return {"publicKey": VAPID_PUBLIC_KEY}

@app.post("/api/push/test")
async def test_push_notification(
    current_user: User = Depends(get_current_user)
):
    """Send a test push notification"""
    success = await send_push_notification(
        current_user.id,
        "Test Notification",
        "Push notifications are working! 🎉",
        {"type": "test"}
    )
    return {"success": success}

# ============== AUTH ENDPOINTS ==============

@app.post("/api/auth/register", response_model=TokenResponse)
async def register(data: UserRegister, request: Request, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    # Rate limiting for registration
    await check_rate_limit(request, 'auth')
    
    # Sanitize inputs
    data.name = sanitize_input(data.name)
    data.email = data.email.lower().strip()
    
    # Validate email format
    if not validate_email(data.email):
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    # Validate password strength
    is_valid, error_msg = validate_password_strength(data.password)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    result = await db.execute(select(User).where(User.email == data.email))
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(status_code=409, detail="Email already in use")
    
    hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
    
    user = User(
        name=data.name,
        email=data.email,
        password=hashed,
        role=data.role if data.role in ['user', 'volunteer'] else 'user',  # Admin registration disabled
        phone=data.phone,
        verification_token=str(uuid.uuid4()),
        email_verified=False
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    # Create email verification token
    verification_token = str(uuid.uuid4())
    verification = EmailVerification(
        user_id=user.id,
        token=verification_token,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
    db.add(verification)
    await db.commit()
    
    # Get frontend URL from request
    frontend_url = request.headers.get('origin', 'https://jamaica-care.com')
    
    # Send welcome email and verification email in background
    background_tasks.add_task(send_welcome_email, user.email, user.name)
    background_tasks.add_task(send_email_verification, user.email, user.name, verification_token, frontend_url)
    
    # Log security event
    log_security_event('user_registered', request, {'email': user.email, 'role': user.role})
    
    token = create_token(user.id, user.role)
    
    return TokenResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            phone=user.phone
        )
    )

@app.post("/api/auth/login", response_model=TokenResponse)
async def login(data: UserLogin, request: Request, db: AsyncSession = Depends(get_db)):
    # Rate limiting for login
    await check_rate_limit(request, 'auth')
    
    client_ip = get_client_ip(request)
    
    # Check if IP is blocked due to brute force
    if brute_force_protection.is_blocked(client_ip):
        log_security_event('brute_force_blocked', request, {'email': data.email})
        raise HTTPException(status_code=429, detail="Too many failed attempts. Please try again in 5 minutes.")
    
    # Sanitize email
    data.email = data.email.lower().strip()
    
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    
    if not user:
        brute_force_protection.record_failure(client_ip)
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    
    # Check if account is locked due to failed login attempts
    if user.locked_until and user.locked_until > datetime.utcnow():
        remaining_minutes = int((user.locked_until - datetime.utcnow()).total_seconds() / 60) + 1
        log_security_event('account_locked_login_attempt', request, {'email': data.email})
        raise HTTPException(
            status_code=423, 
            detail=f"Account is locked due to too many failed login attempts. Please reset your password or try again in {remaining_minutes} minute(s)."
        )
    
    if not user.password or not bcrypt.checkpw(data.password.encode(), user.password.encode()):
        brute_force_protection.record_failure(client_ip)
        
        # Increment failed login attempts
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        
        # Lock account after 3 failed attempts
        if user.failed_login_attempts >= 3:
            user.locked_until = datetime.utcnow() + timedelta(minutes=30)  # Lock for 30 minutes
            await db.commit()
            log_security_event('account_locked', request, {'email': data.email, 'failed_attempts': user.failed_login_attempts})
            raise HTTPException(
                status_code=423, 
                detail="Account has been locked after 3 failed login attempts. Please reset your password to unlock your account."
            )
        
        await db.commit()
        remaining_attempts = 3 - user.failed_login_attempts
        log_security_event('failed_login', request, {'email': data.email, 'failed_attempts': user.failed_login_attempts})
        raise HTTPException(status_code=401, detail=f"Invalid password. {remaining_attempts} attempt(s) remaining before account lockout.")
    
    # Clear brute force on successful login
    brute_force_protection.clear(client_ip)
    
    # Reset failed login attempts on successful login
    if user.failed_login_attempts > 0 or user.locked_until:
        user.failed_login_attempts = 0
        user.locked_until = None
        await db.commit()
    
    is_premium = await check_user_premium(user.id, db)
    token = create_token(user.id, user.role)
    
    log_security_event('successful_login', request, {'email': user.email, 'role': user.role})
    
    return TokenResponse(
        token=token,
        user=UserResponse(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
            is_active=user.is_active,
            is_premium=is_premium,
            phone=user.phone,
            avatar_url=user.avatar_url,
            latitude=user.latitude,
            longitude=user.longitude
        )
    )

@app.get("/api/auth/verify")
async def verify_auth(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    is_premium = await check_user_premium(current_user.id, db)
    return {
        "status": "ok",
        "user": UserResponse(
            id=current_user.id,
            name=current_user.name,
            email=current_user.email,
            role=current_user.role,
            is_active=current_user.is_active,
            is_premium=is_premium,
            phone=current_user.phone,
            avatar_url=current_user.avatar_url,
            latitude=current_user.latitude,
            longitude=current_user.longitude
        )
    }

@app.post("/api/auth/forgotpassword")
async def forgot_password(data: ForgotPasswordRequest, request: Request, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="No account found with this email address")
    
    token = str(uuid.uuid4())
    user.reset_token = token
    await db.commit()
    
    # Get frontend URL from request origin or default
    frontend_url = request.headers.get('origin', 'https://jamaicacare.com')
    
    # Send password reset email in background
    background_tasks.add_task(send_password_reset_email, user.email, user.name, token, frontend_url)
    
    return {
        "success": True,
        "message": "Password reset instructions have been sent to your email. Please check your inbox."
    }

@app.post("/api/auth/resetpassword/{token}")
async def reset_password(token: str, data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.reset_token == token))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=400, detail="Invalid token")
    
    hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
    user.password = hashed
    user.reset_token = None
    # Unlock account on password reset
    user.failed_login_attempts = 0
    user.locked_until = None
    await db.commit()
    
    return {"message": "Password updated successfully. Your account has been unlocked."}

# Change Password (for logged-in users)
class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

@app.post("/api/auth/change-password")
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Change password for logged-in user"""
    # Verify current password
    if not current_user.password or not bcrypt.checkpw(data.current_password.encode(), current_user.password.encode()):
        raise HTTPException(status_code=401, detail="Current password is incorrect")
    
    # Validate new password strength
    is_valid, error_msg = validate_password_strength(data.new_password)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # Hash and save new password
    hashed = bcrypt.hashpw(data.new_password.encode(), bcrypt.gensalt()).decode()
    current_user.password = hashed
    await db.commit()
    
    return {"success": True, "message": "Password changed successfully"}

# Notification Preferences
class NotificationPreferencesData(BaseModel):
    emailEnabled: bool = True
    newRequests: bool = True
    volunteerResponses: bool = True
    messages: bool = True
    weeklySummary: bool = False

@app.get("/api/users/notification-preferences")
async def get_notification_preferences(current_user: User = Depends(get_current_user)):
    """Get user's notification preferences"""
    # Return stored preferences or defaults
    # In a real app, these would be stored in the database
    return {
        "emailEnabled": True,
        "newRequests": True,
        "volunteerResponses": True,
        "messages": True,
        "weeklySummary": False
    }

@app.put("/api/users/notification-preferences")
async def update_notification_preferences(
    data: NotificationPreferencesData,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user's notification preferences"""
    # In a real app, save these to the database
    # For now, just return success
    return {"success": True, "message": "Preferences updated"}

# ============== GOOGLE OAUTH (Direct - No Emergent) ==============

GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')

class GoogleCallbackRequest(BaseModel):
    code: str
    redirect_uri: str

@app.post("/api/auth/google/callback")
async def google_callback(data: GoogleCallbackRequest, db: AsyncSession = Depends(get_db)):
    """Handle Google OAuth callback - exchange code for token and get user info"""
    try:
        if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
            raise HTTPException(status_code=500, detail="Google OAuth not configured")
        
        async with httpx.AsyncClient() as client:
            # Step 1: Exchange authorization code for access token
            token_url = "https://oauth2.googleapis.com/token"
            token_data = {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "redirect_uri": data.redirect_uri,
                "code": data.code,
                "grant_type": "authorization_code"
            }
            
            token_response = await client.post(token_url, data=token_data, timeout=10.0)
            
            if token_response.status_code != 200:
                error_data = token_response.json()
                error_msg = error_data.get('error_description', error_data.get('error', 'Failed to get access token'))
                raise HTTPException(status_code=401, detail=f"Google auth failed: {error_msg}")
            
            token_result = token_response.json()
            access_token = token_result.get('access_token')
            
            if not access_token:
                raise HTTPException(status_code=401, detail="No access token received from Google")
            
            # Step 2: Get user info from Google
            user_url = "https://www.googleapis.com/oauth2/v2/userinfo"
            headers = {"Authorization": f"Bearer {access_token}"}
            
            user_response = await client.get(user_url, headers=headers, timeout=10.0)
            
            if user_response.status_code != 200:
                raise HTTPException(status_code=401, detail="Failed to get user info from Google")
            
            google_data = user_response.json()
            
            email = google_data.get('email')
            if not email:
                raise HTTPException(status_code=400, detail="Could not get email from Google")
            
            name = google_data.get('name', email.split('@')[0])
            avatar_url = google_data.get('picture')
            provider_id = google_data.get('id')
            
            # Check if user exists by email or Google provider_id
            result = await db.execute(
                select(User).where(
                    (User.email == email) | 
                    ((User.provider == 'google') & (User.provider_id == provider_id))
                )
            )
            user = result.scalar_one_or_none()
            
            if user:
                # Update existing user with Google info
                if avatar_url and not user.avatar_url:
                    user.avatar_url = avatar_url
                if not user.provider:
                    user.provider = 'google'
                    user.provider_id = provider_id
                user.is_verified = True
                await db.commit()
                await db.refresh(user)
            else:
                # Create new user
                user = User(
                    name=name,
                    email=email,
                    provider='google',
                    provider_id=provider_id,
                    avatar_url=avatar_url,
                    is_verified=True,
                    role='user'
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
            
            # Generate JWT token
            token = create_token(user.id, user.role)
            is_premium = await check_user_premium(user.id, db)
            
            return {
                "token": token,
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "role": user.role,
                    "is_active": user.is_active,
                    "is_premium": is_premium,
                    "avatar_url": user.avatar_url
                }
            }
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Google authentication timeout")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Google authentication failed: {str(e)}")

# ============== FACEBOOK OAUTH ==============

FACEBOOK_APP_ID = os.environ.get('FACEBOOK_APP_ID')
FACEBOOK_APP_SECRET = os.environ.get('FACEBOOK_APP_SECRET')

class FacebookCallbackRequest(BaseModel):
    code: str
    redirect_uri: str

@app.post("/api/auth/facebook/callback")
async def facebook_callback(data: FacebookCallbackRequest, db: AsyncSession = Depends(get_db)):
    """Handle Facebook OAuth callback - exchange code for token and get user info"""
    try:
        if not FACEBOOK_APP_ID or not FACEBOOK_APP_SECRET:
            raise HTTPException(status_code=500, detail="Facebook OAuth not configured")
        
        async with httpx.AsyncClient() as client:
            # Step 1: Exchange authorization code for access token
            token_url = "https://graph.facebook.com/v20.0/oauth/access_token"
            token_params = {
                "client_id": FACEBOOK_APP_ID,
                "client_secret": FACEBOOK_APP_SECRET,
                "redirect_uri": data.redirect_uri,
                "code": data.code
            }
            
            token_response = await client.get(token_url, params=token_params, timeout=10.0)
            
            if token_response.status_code != 200:
                error_data = token_response.json()
                error_msg = error_data.get('error', {}).get('message', 'Failed to get access token')
                raise HTTPException(status_code=401, detail=f"Facebook auth failed: {error_msg}")
            
            token_data = token_response.json()
            access_token = token_data.get('access_token')
            
            if not access_token:
                raise HTTPException(status_code=401, detail="No access token received from Facebook")
            
            # Step 2: Get user info from Facebook Graph API
            user_url = "https://graph.facebook.com/v20.0/me"
            user_params = {
                "fields": "id,name,email,picture.type(large)",
                "access_token": access_token
            }
            
            user_response = await client.get(user_url, params=user_params, timeout=10.0)
            
            if user_response.status_code != 200:
                raise HTTPException(status_code=401, detail="Failed to get user info from Facebook")
            
            fb_data = user_response.json()
            
            # Facebook might not return email if user hasn't granted permission
            email = fb_data.get('email')
            if not email:
                # Use Facebook ID as fallback email identifier
                email = f"fb_{fb_data['id']}@facebook.placeholder"
            
            name = fb_data.get('name', 'Facebook User')
            provider_id = fb_data.get('id')
            avatar_url = fb_data.get('picture', {}).get('data', {}).get('url')
            
            # Check if user exists by email or Facebook provider_id
            result = await db.execute(
                select(User).where(
                    (User.email == email) | 
                    ((User.provider == 'facebook') & (User.provider_id == provider_id))
                )
            )
            user = result.scalar_one_or_none()
            
            if user:
                # Update existing user with Facebook info
                if avatar_url and not user.avatar_url:
                    user.avatar_url = avatar_url
                if not user.provider:
                    user.provider = 'facebook'
                    user.provider_id = provider_id
                user.is_verified = True
                await db.commit()
                await db.refresh(user)
            else:
                # Create new user
                user = User(
                    name=name,
                    email=email,
                    provider='facebook',
                    provider_id=provider_id,
                    avatar_url=avatar_url,
                    is_verified=True,
                    role='user'
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
            
            # Generate JWT token
            token = create_token(user.id, user.role)
            is_premium = await check_user_premium(user.id, db)
            
            return {
                "token": token,
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "role": user.role,
                    "is_active": user.is_active,
                    "is_premium": is_premium,
                    "avatar_url": user.avatar_url
                }
            }
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Facebook authentication timeout")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Facebook authentication failed: {str(e)}")

# ============== USER PROFILE ==============

@app.get("/api/users/profile")
async def get_profile(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    is_premium = await check_user_premium(current_user.id, db)
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        is_premium=is_premium,
        is_verified=current_user.is_verified,
        phone=current_user.phone,
        avatar_url=current_user.avatar_url,
        parish=current_user.parish,
        latitude=current_user.latitude,
        longitude=current_user.longitude
    )

@app.put("/api/users/profile")
async def update_profile(data: ProfileUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if data.name:
        current_user.name = data.name
    if data.phone is not None:
        current_user.phone = data.phone
    if data.parish is not None:
        current_user.parish = data.parish
    if data.latitude is not None:
        current_user.latitude = data.latitude
    if data.longitude is not None:
        current_user.longitude = data.longitude
    
    await db.commit()
    await db.refresh(current_user)
    
    is_premium = await check_user_premium(current_user.id, db)
    return UserResponse(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        is_premium=is_premium,
        is_verified=current_user.is_verified,
        phone=current_user.phone,
        avatar_url=current_user.avatar_url,
        parish=current_user.parish,
        latitude=current_user.latitude,
        longitude=current_user.longitude
    )

@app.put("/api/users/location")
async def update_location(latitude: float, longitude: float, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    current_user.latitude = latitude
    current_user.longitude = longitude
    await db.commit()
    return {"message": "Location updated"}

# Update user role (for social login users selecting their role)
class UpdateRoleRequest(BaseModel):
    role: str

@app.put("/api/users/{user_id}/role")
async def update_user_role(
    user_id: str,
    data: UpdateRoleRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Allow users to update their own role (user/volunteer) - used for social login role selection"""
    # Users can only update their own role
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="You can only update your own role")
    
    # Only allow user or volunteer roles (not admin)
    if data.role not in ['user', 'volunteer']:
        raise HTTPException(status_code=400, detail="Invalid role. Must be 'user' or 'volunteer'")
    
    current_user.role = data.role
    await db.commit()
    await db.refresh(current_user)
    
    return {
        "message": "Role updated successfully",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role
        }
    }

# ============== PROFILE PICTURE UPLOAD ==============

ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"]
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

@app.post("/api/users/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload profile picture for current user"""
    # Validate file type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: JPEG, PNG, WebP, GIF")
    
    # Read file and check size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size: 5MB")
    
    # Generate unique filename
    file_ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}.{file_ext}"
    
    # Save file
    file_path = UPLOADS_DIR / "avatars" / filename
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Update user avatar_url
    avatar_url = f"/api/uploads/avatars/{filename}"
    current_user.avatar_url = avatar_url
    await db.commit()
    
    return {"avatar_url": avatar_url, "message": "Profile picture uploaded successfully"}

@app.delete("/api/users/avatar")
async def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete current user's profile picture"""
    if current_user.avatar_url:
        # Try to delete the file
        try:
            filename = current_user.avatar_url.split('/')[-1]
            file_path = UPLOADS_DIR / "avatars" / filename
            if file_path.exists():
                file_path.unlink()
        except Exception:
            pass  # File might not exist, that's ok
        
        current_user.avatar_url = None
        await db.commit()
    
    return {"message": "Profile picture removed"}

# ============== VOLUNTEER MATCHING ALGORITHM ==============

@app.get("/api/volunteers/match")
async def get_matched_volunteers(
    parish: Optional[str] = None,
    request_id: Optional[str] = None,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get volunteers matched by parish and verification status, sorted by rating/activity"""
    
    # Build base query for active, verified volunteers
    query = select(User, VolunteerStats).outerjoin(
        VolunteerStats, User.id == VolunteerStats.user_id
    ).where(
        User.role == 'volunteer',
        User.is_active == True
    )
    
    # Filter by parish if specified
    target_parish = parish
    if request_id and not parish:
        # Get parish from the request
        req_result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
        request = req_result.scalar_one_or_none()
        if request:
            target_parish = request.parish
    
    if target_parish:
        # First priority: same parish
        # Second priority: same region
        parish_info = next((p for p in JAMAICA_PARISHES if p['id'] == target_parish), None)
        if parish_info:
            region = parish_info['region']
            same_region_parishes = [p['id'] for p in JAMAICA_PARISHES if p['region'] == region]
            
            # Order by: verified first, then same parish, then same region, then by points
            query = query.order_by(
                User.is_verified.desc(),
                (User.parish == target_parish).desc(),
                User.parish.in_(same_region_parishes).desc(),
                func.coalesce(VolunteerStats.total_points, 0).desc()
            )
    else:
        # Just order by verified and points
        query = query.order_by(
            User.is_verified.desc(),
            func.coalesce(VolunteerStats.total_points, 0).desc()
        )
    
    query = query.limit(limit)
    result = await db.execute(query)
    rows = result.fetchall()
    
    volunteers = []
    for row in rows:
        user = row[0]
        stats = row[1]
        
        volunteers.append({
            "id": user.id,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "parish": user.parish,
            "is_verified": user.is_verified,
            "match_score": calculate_match_score(user, stats, target_parish),
            "stats": {
                "total_points": stats.total_points if stats else 0,
                "level": stats.level if stats else 1,
                "requests_completed": stats.requests_completed if stats else 0,
                "badges": json.loads(stats.badges) if stats and stats.badges else []
            } if stats else None
        })
    
    return {"volunteers": volunteers, "parish_filter": target_parish}

def calculate_match_score(user: User, stats, target_parish: Optional[str]) -> int:
    """Calculate a match score for volunteer-request matching"""
    score = 0
    
    # Verification bonus
    if user.is_verified:
        score += 50
    
    # Parish matching
    if target_parish:
        if user.parish == target_parish:
            score += 30  # Same parish
        else:
            # Check if same region
            user_parish_info = next((p for p in JAMAICA_PARISHES if p['id'] == user.parish), None)
            target_parish_info = next((p for p in JAMAICA_PARISHES if p['id'] == target_parish), None)
            if user_parish_info and target_parish_info and user_parish_info['region'] == target_parish_info['region']:
                score += 15  # Same region
    
    # Activity bonus based on stats
    if stats:
        if stats.total_points >= 1000:
            score += 20
        elif stats.total_points >= 500:
            score += 15
        elif stats.total_points >= 100:
            score += 10
        
        if stats.requests_completed >= 10:
            score += 10
    
    return score

@app.get("/api/volunteers/nearby")
async def get_nearby_volunteers(
    latitude: float,
    longitude: float,
    radius_km: float = 50,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Get volunteers within a certain radius, sorted by distance"""
    
    result = await db.execute(
        select(User, VolunteerStats).outerjoin(
            VolunteerStats, User.id == VolunteerStats.user_id
        ).where(
            User.role == 'volunteer',
            User.is_active == True,
            User.latitude.isnot(None),
            User.longitude.isnot(None)
        )
    )
    rows = result.fetchall()
    
    volunteers_with_distance = []
    for row in rows:
        user = row[0]
        stats = row[1]
        
        distance = calculate_distance(latitude, longitude, user.latitude, user.longitude)
        
        if distance <= radius_km:
            volunteers_with_distance.append({
                "id": user.id,
                "name": user.name,
                "avatar_url": user.avatar_url,
                "parish": user.parish,
                "is_verified": user.is_verified,
                "distance_km": round(distance, 2),
                "stats": {
                    "total_points": stats.total_points if stats else 0,
                    "level": stats.level if stats else 1,
                    "requests_completed": stats.requests_completed if stats else 0
                } if stats else None
            })
    
    # Sort by distance
    volunteers_with_distance.sort(key=lambda x: x['distance_km'])
    
    return {"volunteers": volunteers_with_distance[:limit], "radius_km": radius_km}

# ============== REQUESTS ENDPOINTS ==============

@app.get("/api/requests/categories")
async def get_request_categories():
    """Get available request categories"""
    return {"categories": REQUEST_CATEGORIES}

@app.get("/api/requests/urgency-levels")
async def get_urgency_levels():
    """Get available urgency levels"""
    return {"urgency_levels": URGENCY_LEVELS}

@app.post("/api/requests")
async def create_request(data: RequestCreate, request: Request, background_tasks: BackgroundTasks, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    help_request = HelpRequest(
        title=data.title,
        description=data.description,
        budget=data.budget,
        parish=data.parish,
        latitude=data.latitude,
        longitude=data.longitude,
        category=data.category,
        urgency=data.urgency or 'medium',
        user_id=current_user.id
    )
    
    db.add(help_request)
    await db.commit()
    await db.refresh(help_request)
    
    # Notify volunteers in the same parish about the new request
    if data.parish:
        frontend_url = request.headers.get('origin', 'https://jamaicacare.com')
        
        # Get volunteers in the same parish
        volunteers_result = await db.execute(
            select(User).where(
                User.role == 'volunteer',
                User.is_active == True,
                User.parish == data.parish
            )
        )
        volunteers = volunteers_result.scalars().all()
        
        # Send email to each volunteer in background
        for volunteer in volunteers:
            if volunteer.email and volunteer.id != current_user.id:
                background_tasks.add_task(
                    send_help_request_notification,
                    volunteer.email,
                    volunteer.name,
                    data.title,
                    data.description,
                    data.parish,
                    current_user.name,
                    help_request.id,
                    frontend_url
                )
    
    return {
        "id": help_request.id,
        "title": help_request.title,
        "description": help_request.description,
        "status": help_request.status,
        "budget": help_request.budget,
        "is_featured": help_request.is_featured,
        "parish": help_request.parish,
        "latitude": help_request.latitude,
        "longitude": help_request.longitude,
        "category": help_request.category,
        "urgency": help_request.urgency,
        "user_id": help_request.user_id,
        "created_at": help_request.created_at.isoformat() if help_request.created_at else None
    }

@app.get("/api/requests")
async def get_requests(
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db),
    limit: int = 100,
    offset: int = 0
):
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .order_by(HelpRequest.is_featured.desc(), HelpRequest.created_at.desc())
        .limit(min(limit, 200))  # Cap at 200 for performance
        .offset(offset)
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "is_featured": r.is_featured,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "user_id": r.user_id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "User": {
                "id": r.user.id,
                "name": r.user.name,
                "email": r.user.email
            } if r.user else None
        }
        for r in requests
    ]

@app.get("/api/requests/user/{user_id}")
async def get_requests_by_user(
    user_id: str, 
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0
):
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .where(HelpRequest.user_id == user_id)
        .order_by(HelpRequest.created_at.desc())
        .limit(min(limit, 100))  # Cap at 100 for performance
        .offset(offset)
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "is_featured": r.is_featured,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "user_id": r.user_id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "User": {
                "id": r.user.id,
                "name": r.user.name,
                "email": r.user.email
            } if r.user else None
        }
        for r in requests
    ]

@app.get("/api/requests/{request_id}")
async def get_request(request_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user), selectinload(HelpRequest.offers))
        .where(HelpRequest.id == request_id)
    )
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return {
        "id": request.id,
        "title": request.title,
        "description": request.description,
        "status": request.status,
        "budget": request.budget,
        "is_featured": request.is_featured,
        "parish": request.parish,
        "latitude": request.latitude,
        "longitude": request.longitude,
        "user_id": request.user_id,
        "created_at": request.created_at.isoformat() if request.created_at else None,
        "User": {
            "id": request.user.id,
            "name": request.user.name,
            "email": request.user.email
        } if request.user else None
    }

@app.put("/api/requests/{request_id}")
async def update_request(request_id: str, data: RequestUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if current_user.role != 'admin' and request.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if data.title:
        request.title = data.title
    if data.description:
        request.description = data.description
    if data.budget is not None:
        request.budget = data.budget
    if data.status:
        if data.status not in ['pending', 'accepted', 'completed', 'cancelled']:
            raise HTTPException(status_code=400, detail="Invalid status")
        request.status = data.status
    if data.latitude is not None:
        request.latitude = data.latitude
    if data.longitude is not None:
        request.longitude = data.longitude
    
    await db.commit()
    await db.refresh(request)
    
    return {
        "id": request.id,
        "title": request.title,
        "description": request.description,
        "status": request.status,
        "budget": request.budget,
        "is_featured": request.is_featured,
        "latitude": request.latitude,
        "longitude": request.longitude,
        "user_id": request.user_id
    }

@app.delete("/api/requests/{request_id}")
async def delete_request(request_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if current_user.role != 'admin' and request.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.delete(request)
    await db.commit()
    
    return {"message": "Request deleted"}

# ============== OFFERS ENDPOINTS ==============

@app.post("/api/offers")
async def create_offer(data: OfferCreate, request: Request, background_tasks: BackgroundTasks, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .where(HelpRequest.id == data.request_id)
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    offer = Offer(
        request_id=data.request_id,
        message=data.message,
        user_id=current_user.id
    )
    
    db.add(offer)
    await db.commit()
    await db.refresh(offer)
    
    # Notify request owner about the new offer
    if help_request.user and help_request.user.email:
        frontend_url = request.headers.get('origin', 'https://jamaicacare.com')
        background_tasks.add_task(
            send_offer_notification,
            help_request.user.email,
            help_request.user.name,
            help_request.title,
            current_user.name,
            data.message or "",
            help_request.id,
            frontend_url
        )
    
    return {
        "id": offer.id,
        "message": offer.message,
        "status": offer.status,
        "user_id": offer.user_id,
        "request_id": offer.request_id,
        "created_at": offer.created_at.isoformat() if offer.created_at else None
    }

@app.get("/api/offers")
async def get_offers(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role == 'user':
        user_requests = await db.execute(
            select(HelpRequest.id).where(HelpRequest.user_id == current_user.id)
        )
        request_ids = [r[0] for r in user_requests.fetchall()]
        
        if not request_ids:
            return []
        
        result = await db.execute(
            select(Offer)
            .options(selectinload(Offer.user), selectinload(Offer.request).selectinload(HelpRequest.user))
            .where(Offer.request_id.in_(request_ids))
            .order_by(Offer.created_at.desc())
        )
    elif current_user.role == 'volunteer':
        result = await db.execute(
            select(Offer)
            .options(selectinload(Offer.user), selectinload(Offer.request).selectinload(HelpRequest.user))
            .where(Offer.user_id == current_user.id)
            .order_by(Offer.created_at.desc())
        )
    else:
        result = await db.execute(
            select(Offer)
            .options(selectinload(Offer.user), selectinload(Offer.request).selectinload(HelpRequest.user))
            .order_by(Offer.created_at.desc())
        )
    
    offers = result.scalars().all()
    
    response = []
    for o in offers:
        offer_data = {
            "id": o.id,
            "message": o.message,
            "status": o.status,
            "user_id": o.user_id,
            "request_id": o.request_id,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "User": {
                "id": o.user.id,
                "name": o.user.name,
                "latitude": o.user.latitude,
                "longitude": o.user.longitude
            } if o.user else None,
            "Request": {
                "id": o.request.id,
                "title": o.request.title,
                "status": o.request.status,
                "budget": o.request.budget,
                "user_id": o.request.user_id,
                "User": {
                    "id": o.request.user.id,
                    "name": o.request.user.name,
                    "latitude": o.request.user.latitude,
                    "longitude": o.request.user.longitude
                } if o.request.user else None
            } if o.request else None
        }
        
        if current_user.latitude and current_user.longitude:
            if current_user.role == 'user' and o.user and o.user.latitude and o.user.longitude:
                offer_data['distanceKm'] = calculate_distance(
                    current_user.latitude, current_user.longitude,
                    o.user.latitude, o.user.longitude
                )
            elif current_user.role == 'volunteer' and o.request and o.request.user:
                if o.request.user.latitude and o.request.user.longitude:
                    offer_data['distanceKm'] = calculate_distance(
                        current_user.latitude, current_user.longitude,
                        o.request.user.latitude, o.request.user.longitude
                    )
        
        response.append(offer_data)
    
    return response

@app.get("/api/offers/request/{request_id}")
async def get_offers_by_request(request_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.user))
        .where(Offer.request_id == request_id)
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "message": o.message,
            "status": o.status,
            "user_id": o.user_id,
            "request_id": o.request_id,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "User": {
                "id": o.user.id,
                "name": o.user.name
            } if o.user else None
        }
        for o in offers
    ]

@app.put("/api/offers/{offer_id}")
async def update_offer(offer_id: str, data: OfferUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.request))
        .where(Offer.id == offer_id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    if data.status:
        if data.status not in ['pending', 'accepted', 'rejected', 'completed']:
            raise HTTPException(status_code=400, detail="Invalid status")
        
        if data.status in ['accepted', 'rejected']:
            if current_user.role != 'admin' and offer.request.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="Not authorized")
        
        offer.status = data.status
        
        if data.status == 'accepted':
            offer.request.status = 'accepted'
        elif data.status == 'rejected' and offer.request.status == 'accepted':
            offer.request.status = 'pending'
    
    if data.message is not None:
        offer.message = data.message
    
    await db.commit()
    await db.refresh(offer)
    
    return {
        "id": offer.id,
        "message": offer.message,
        "status": offer.status,
        "user_id": offer.user_id,
        "request_id": offer.request_id
    }

# ============== PAYMENT ENDPOINTS ==============

@app.get("/api/payments/plans")
async def get_payment_plans():
    """Get all available payment plans"""
    return {
        "plans": PAYMENT_PLANS,
        "transaction_fee_percent": TRANSACTION_FEE_PERCENT,
        "providers": ["stripe", "paypal"]
    }

# Stripe Integration
@app.post("/api/payments/stripe/checkout")
async def stripe_create_checkout(data: PaymentInitRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Create Stripe checkout session"""
    if data.plan_id not in PAYMENT_PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    plan = PAYMENT_PLANS[data.plan_id]
    
    from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionRequest
    
    success_url = f"{data.origin_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{data.origin_url}/payment/cancel"
    
    stripe_checkout = StripeCheckout(
        api_key=STRIPE_API_KEY,
        webhook_url=f"{data.origin_url}/api/webhook/stripe"
    )
    
    checkout_request = CheckoutSessionRequest(
        amount=float(plan['amount']),
        currency=plan['currency'],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={
            "user_id": current_user.id,
            "plan_id": data.plan_id,
            "payment_type": "subscription" if 'monthly' in data.plan_id or 'yearly' in data.plan_id else "one_time"
        }
    )
    
    session = await stripe_checkout.create_checkout_session(checkout_request)
    
    # Create transaction record
    transaction = PaymentTransaction(
        user_id=current_user.id,
        amount=plan['amount'],
        currency=plan['currency'],
        payment_type=data.plan_id,
        payment_provider='stripe',
        session_id=session.session_id,
        status='initiated',
        extra_data=json.dumps({"plan_id": data.plan_id})
    )
    db.add(transaction)
    await db.commit()
    
    return {"url": session.url, "session_id": session.session_id}

@app.get("/api/payments/stripe/status/{session_id}")
async def stripe_check_status(session_id: str, db: AsyncSession = Depends(get_db)):
    """Check Stripe payment status"""
    from emergentintegrations.payments.stripe.checkout import StripeCheckout
    
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url="")
    status = await stripe_checkout.get_checkout_status(session_id)
    
    # Update transaction
    result = await db.execute(
        select(PaymentTransaction).where(PaymentTransaction.session_id == session_id)
    )
    transaction = result.scalar_one_or_none()
    
    if transaction and transaction.status != 'completed':
        if status.payment_status == 'paid':
            transaction.status = 'completed'
            
            # Activate subscription if applicable
            metadata = json.loads(transaction.extra_data) if transaction.extra_data else {}
            plan_id = metadata.get('plan_id', '')
            
            if 'premium' in plan_id:
                subscription = Subscription(
                    user_id=transaction.user_id,
                    plan_id=plan_id,
                    status='active',
                    payment_provider='stripe',
                    provider_subscription_id=session_id,
                    current_period_start=datetime.utcnow(),
                    current_period_end=datetime.utcnow() + timedelta(days=30 if 'monthly' in plan_id else 365)
                )
                db.add(subscription)
            
            await db.commit()
        elif status.status == 'expired':
            transaction.status = 'failed'
            await db.commit()
    
    return {
        "status": status.status,
        "payment_status": status.payment_status,
        "amount": status.amount_total / 100,
        "currency": status.currency
    }

@app.post("/api/webhook/stripe")
async def stripe_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Handle Stripe webhooks"""
    from emergentintegrations.payments.stripe.checkout import StripeCheckout
    
    body = await request.body()
    signature = request.headers.get("Stripe-Signature", "")
    
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url="")
    
    try:
        event = await stripe_checkout.handle_webhook(body, signature)
        
        if event.payment_status == 'paid':
            result = await db.execute(
                select(PaymentTransaction).where(PaymentTransaction.session_id == event.session_id)
            )
            transaction = result.scalar_one_or_none()
            
            if transaction and transaction.status != 'completed':
                transaction.status = 'completed'
                await db.commit()
        
        return {"status": "processed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

# PayPal Integration
@app.post("/api/payments/paypal/create-order")
async def paypal_create_order(data: PaymentInitRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Create PayPal order"""
    if data.plan_id not in PAYMENT_PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    plan = PAYMENT_PLANS[data.plan_id]
    
    async with httpx.AsyncClient() as client:
        # Get access token
        auth_response = await client.post(
            "https://api-m.sandbox.paypal.com/v1/oauth2/token",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={"grant_type": "client_credentials"},
            auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
        )
        
        if auth_response.status_code != 200:
            raise HTTPException(status_code=500, detail="PayPal authentication failed")
        
        access_token = auth_response.json()["access_token"]
        
        # Create order
        order_response = await client.post(
            "https://api-m.sandbox.paypal.com/v2/checkout/orders",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}"
            },
            json={
                "intent": "CAPTURE",
                "purchase_units": [{
                    "reference_id": f"{current_user.id}_{data.plan_id}",
                    "amount": {
                        "currency_code": plan['currency'].upper(),
                        "value": f"{plan['amount']:.2f}"
                    },
                    "description": plan['name']
                }],
                "application_context": {
                    "return_url": f"{data.origin_url}/payment/success?provider=paypal",
                    "cancel_url": f"{data.origin_url}/payment/cancel"
                }
            }
        )
        
        if order_response.status_code not in [200, 201]:
            raise HTTPException(status_code=500, detail="Failed to create PayPal order")
        
        order_data = order_response.json()
        
        # Create transaction record
        transaction = PaymentTransaction(
            user_id=current_user.id,
            amount=plan['amount'],
            currency=plan['currency'],
            payment_type=data.plan_id,
            payment_provider='paypal',
            session_id=order_data['id'],
            status='initiated',
            extra_data=json.dumps({"plan_id": data.plan_id})
        )
        db.add(transaction)
        await db.commit()
        
        # Get approval URL
        approval_url = next(
            (link['href'] for link in order_data['links'] if link['rel'] == 'approve'),
            None
        )
        
        return {"order_id": order_data['id'], "approval_url": approval_url}

@app.post("/api/payments/paypal/capture/{order_id}")
async def paypal_capture_order(order_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Capture PayPal payment"""
    async with httpx.AsyncClient() as client:
        # Get access token
        auth_response = await client.post(
            "https://api-m.sandbox.paypal.com/v1/oauth2/token",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={"grant_type": "client_credentials"},
            auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
        )
        
        access_token = auth_response.json()["access_token"]
        
        # Capture order
        capture_response = await client.post(
            f"https://api-m.sandbox.paypal.com/v2/checkout/orders/{order_id}/capture",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {access_token}"
            }
        )
        
        if capture_response.status_code not in [200, 201]:
            raise HTTPException(status_code=500, detail="Failed to capture PayPal payment")
        
        capture_data = capture_response.json()
        
        # Update transaction
        result = await db.execute(
            select(PaymentTransaction).where(PaymentTransaction.session_id == order_id)
        )
        transaction = result.scalar_one_or_none()
        
        if transaction and capture_data['status'] == 'COMPLETED':
            transaction.status = 'completed'
            transaction.payment_id = capture_data['purchase_units'][0]['payments']['captures'][0]['id']
            
            # Activate subscription if applicable
            metadata = json.loads(transaction.extra_data) if transaction.extra_data else {}
            plan_id = metadata.get('plan_id', '')
            
            if 'premium' in plan_id:
                subscription = Subscription(
                    user_id=transaction.user_id,
                    plan_id=plan_id,
                    status='active',
                    payment_provider='paypal',
                    provider_subscription_id=order_id,
                    current_period_start=datetime.utcnow(),
                    current_period_end=datetime.utcnow() + timedelta(days=30 if 'monthly' in plan_id else 365)
                )
                db.add(subscription)
            
            await db.commit()
        
        return {
            "status": capture_data['status'],
            "order_id": order_id
        }

# Donations
@app.post("/api/payments/donate")
async def create_donation(data: DonationRequest, user: Optional[User] = Depends(get_optional_user), db: AsyncSession = Depends(get_db)):
    """Create donation payment"""
    amount = data.amount
    if data.plan_id and data.plan_id in PAYMENT_PLANS:
        amount = PAYMENT_PLANS[data.plan_id]['amount']
    
    if not amount or amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid donation amount")
    
    if data.provider == 'stripe':
        from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionRequest
        
        success_url = f"{data.origin_url}/donation/success?session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{data.origin_url}/donation"
        
        stripe_checkout = StripeCheckout(
            api_key=STRIPE_API_KEY,
            webhook_url=f"{data.origin_url}/api/webhook/stripe"
        )
        
        checkout_request = CheckoutSessionRequest(
            amount=float(amount),
            currency='usd',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                "user_id": user.id if user else "anonymous",
                "payment_type": "donation",
                "donor_name": data.donor_name or "Anonymous",
                "message": data.message or ""
            }
        )
        
        session = await stripe_checkout.create_checkout_session(checkout_request)
        
        # Create transaction record
        transaction = PaymentTransaction(
            user_id=user.id if user else None,
            amount=amount,
            currency='usd',
            payment_type='donation',
            payment_provider='stripe',
            session_id=session.session_id,
            status='initiated',
            extra_data=json.dumps({
                "donor_name": data.donor_name,
                "donor_email": data.donor_email,
                "message": data.message,
                "is_anonymous": data.is_anonymous
            })
        )
        db.add(transaction)
        await db.commit()
        
        return {"url": session.url, "session_id": session.session_id}
    
    elif data.provider == 'paypal':
        async with httpx.AsyncClient() as client:
            auth_response = await client.post(
                "https://api-m.sandbox.paypal.com/v1/oauth2/token",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={"grant_type": "client_credentials"},
                auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
            )
            
            access_token = auth_response.json()["access_token"]
            
            order_response = await client.post(
                "https://api-m.sandbox.paypal.com/v2/checkout/orders",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {access_token}"
                },
                json={
                    "intent": "CAPTURE",
                    "purchase_units": [{
                        "reference_id": f"donation_{uuid.uuid4().hex[:8]}",
                        "amount": {
                            "currency_code": "USD",
                            "value": f"{amount:.2f}"
                        },
                        "description": "Donation to Jamaica Care"
                    }],
                    "application_context": {
                        "return_url": f"{data.origin_url}/donation/success?provider=paypal",
                        "cancel_url": f"{data.origin_url}/donation"
                    }
                }
            )
            
            order_data = order_response.json()
            
            # Create transaction record
            transaction = PaymentTransaction(
                user_id=user.id if user else None,
                amount=amount,
                currency='usd',
                payment_type='donation',
                payment_provider='paypal',
                session_id=order_data['id'],
                status='initiated',
                extra_data=json.dumps({
                    "donor_name": data.donor_name,
                    "donor_email": data.donor_email,
                    "message": data.message,
                    "is_anonymous": data.is_anonymous
                })
            )
            db.add(transaction)
            await db.commit()
            
            approval_url = next(
                (link['href'] for link in order_data['links'] if link['rel'] == 'approve'),
                None
            )
            
            return {"order_id": order_data['id'], "approval_url": approval_url}
    
    raise HTTPException(status_code=400, detail="Invalid payment provider")

# Feature Request Payment
@app.post("/api/payments/feature-request")
async def feature_request_payment(data: FeatureRequestPayment, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Pay to feature a help request"""
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == data.request_id))
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if request.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if request.is_featured:
        raise HTTPException(status_code=400, detail="Request is already featured")
    
    plan = PAYMENT_PLANS['featured_request']
    
    if data.provider == 'stripe':
        from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionRequest
        
        success_url = f"{data.origin_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}&request_id={data.request_id}"
        cancel_url = f"{data.origin_url}/requests/{data.request_id}"
        
        stripe_checkout = StripeCheckout(
            api_key=STRIPE_API_KEY,
            webhook_url=f"{data.origin_url}/api/webhook/stripe"
        )
        
        checkout_request = CheckoutSessionRequest(
            amount=float(plan['amount']),
            currency=plan['currency'],
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                "user_id": current_user.id,
                "payment_type": "featured_request",
                "request_id": data.request_id
            }
        )
        
        session = await stripe_checkout.create_checkout_session(checkout_request)
        
        # Create transaction record
        transaction = PaymentTransaction(
            user_id=current_user.id,
            amount=plan['amount'],
            currency=plan['currency'],
            payment_type='featured_request',
            payment_provider='stripe',
            session_id=session.session_id,
            request_id=data.request_id,
            status='initiated',
            extra_data=json.dumps({"request_id": data.request_id})
        )
        db.add(transaction)
        await db.commit()
        
        return {"url": session.url, "session_id": session.session_id}
    
    raise HTTPException(status_code=400, detail="Invalid payment provider")

# Transaction fee on completed requests
@app.post("/api/payments/complete-request/{request_id}")
async def complete_request_with_fee(request_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Mark request as completed and calculate platform fee"""
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.offers))
        .where(HelpRequest.id == request_id)
    )
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    request.status = 'completed'
    
    # Calculate and record platform fee if budget exists
    if request.budget and request.budget > 0:
        fee_amount = request.budget * (TRANSACTION_FEE_PERCENT / 100)
        
        transaction = PaymentTransaction(
            user_id=current_user.id,
            amount=fee_amount,
            currency='usd',
            payment_type='transaction_fee',
            payment_provider='platform',
            request_id=request_id,
            status='completed',
            extra_data=json.dumps({
                "request_id": request_id,
                "budget": request.budget,
                "fee_percent": TRANSACTION_FEE_PERCENT
            })
        )
        db.add(transaction)
    
    await db.commit()
    
    return {
        "message": "Request completed",
        "request_id": request_id,
        "platform_fee": request.budget * (TRANSACTION_FEE_PERCENT / 100) if request.budget else 0
    }

# Subscription Management
@app.get("/api/subscriptions/my")
async def get_my_subscriptions(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get current user's subscriptions"""
    result = await db.execute(
        select(Subscription)
        .where(Subscription.user_id == current_user.id)
        .order_by(Subscription.created_at.desc())
    )
    subscriptions = result.scalars().all()
    
    return [
        {
            "id": s.id,
            "plan_id": s.plan_id,
            "status": s.status,
            "payment_provider": s.payment_provider,
            "current_period_start": s.current_period_start.isoformat() if s.current_period_start else None,
            "current_period_end": s.current_period_end.isoformat() if s.current_period_end else None,
            "created_at": s.created_at.isoformat() if s.created_at else None
        }
        for s in subscriptions
    ]

@app.get("/api/payments/transactions")
async def get_my_transactions(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get current user's payment transactions"""
    result = await db.execute(
        select(PaymentTransaction)
        .where(PaymentTransaction.user_id == current_user.id)
        .order_by(PaymentTransaction.created_at.desc())
    )
    transactions = result.scalars().all()
    
    return [
        {
            "id": t.id,
            "amount": t.amount,
            "currency": t.currency,
            "payment_type": t.payment_type,
            "payment_provider": t.payment_provider,
            "status": t.status,
            "created_at": t.created_at.isoformat() if t.created_at else None
        }
        for t in transactions
    ]

# ============== ADMIN ENDPOINTS ==============

@app.get("/api/admin/users")
async def admin_get_users(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "phone": u.phone,
            "created_at": u.created_at.isoformat() if u.created_at else None
        }
        for u in users
    ]

@app.get("/api/admin/requests")
async def admin_get_requests(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .order_by(HelpRequest.created_at.desc())
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "is_featured": r.is_featured,
            "user_id": r.user_id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "User": {
                "id": r.user.id,
                "name": r.user.name,
                "email": r.user.email,
                "role": r.user.role
            } if r.user else None
        }
        for r in requests
    ]

@app.get("/api/admin/offers")
async def admin_get_offers(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.user), selectinload(Offer.request).selectinload(HelpRequest.user))
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "message": o.message,
            "status": o.status,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "User": {
                "id": o.user.id,
                "name": o.user.name,
                "email": o.user.email
            } if o.user else None,
            "Request": {
                "id": o.request.id,
                "title": o.request.title,
                "status": o.request.status,
                "user_id": o.request.user_id,
                "User": {
                    "id": o.request.user.id,
                    "name": o.request.user.name,
                    "email": o.request.user.email
                } if o.request.user else None
            } if o.request else None
        }
        for o in offers
    ]

@app.get("/api/admin/transactions")
async def admin_get_transactions(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(PaymentTransaction)
        .order_by(PaymentTransaction.created_at.desc())
    )
    transactions = result.scalars().all()
    
    total_revenue = sum(t.amount for t in transactions if t.status == 'completed')
    
    return {
        "total_revenue": total_revenue,
        "transactions": [
            {
                "id": t.id,
                "user_id": t.user_id,
                "amount": t.amount,
                "currency": t.currency,
                "payment_type": t.payment_type,
                "payment_provider": t.payment_provider,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in transactions
        ]
    }

@app.delete("/api/admin/users/{user_id}")
async def admin_delete_user(user_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    await db.delete(user)
    await db.commit()
    
    return {"message": "User deleted"}

@app.put("/api/admin/users/{user_id}/toggle")
async def admin_toggle_user(user_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own account")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = not user.is_active
    await db.commit()
    
    return {
        "message": "User activated" if user.is_active else "User deactivated",
        "is_active": user.is_active
    }

class AdminUserUpdate(BaseModel):
    is_verified: Optional[bool] = None
    is_premium: Optional[bool] = None
    role: Optional[str] = None

@app.put("/api/admin/users/{user_id}/status")
async def admin_update_user_status(user_id: str, data: AdminUserUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Update user verification, premium, or role status"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if data.is_verified is not None:
        user.is_verified = data.is_verified
    if data.is_premium is not None:
        user.is_premium = data.is_premium
    if data.role is not None and data.role in ['user', 'volunteer', 'admin']:
        user.role = data.role
    
    await db.commit()
    
    return {
        "message": "User updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_verified": user.is_verified,
            "is_premium": user.is_premium
        }
    }

@app.put("/api/admin/requests/{request_id}")
async def admin_update_request(request_id: str, data: RequestUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if data.status:
        if data.status not in ['pending', 'accepted', 'completed', 'cancelled']:
            raise HTTPException(status_code=400, detail="Invalid status")
        request.status = data.status
    
    await db.commit()
    await db.refresh(request)
    
    return {"id": request.id, "status": request.status}

@app.put("/api/admin/offers/{offer_id}")
async def admin_update_offer(offer_id: str, data: OfferUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.request))
        .where(Offer.id == offer_id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    if data.status:
        if data.status not in ['pending', 'accepted', 'rejected', 'completed']:
            raise HTTPException(status_code=400, detail="Invalid status")
        offer.status = data.status
        
        if data.status == 'accepted':
            offer.request.status = 'accepted'
        elif data.status == 'rejected':
            offer.request.status = 'pending'
    
    await db.commit()
    
    return {"id": offer.id, "status": offer.status}

# ============== ADMIN ANALYTICS DASHBOARD ==============

@app.get("/api/admin/analytics")
async def admin_get_analytics(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Comprehensive admin analytics dashboard"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from sqlalchemy import func
    from datetime import timedelta
    
    now = datetime.utcnow()
    thirty_days_ago = now - timedelta(days=30)
    seven_days_ago = now - timedelta(days=7)
    
    # User statistics
    total_users = await db.execute(select(func.count(User.id)))
    total_users = total_users.scalar() or 0
    
    new_users_30d = await db.execute(
        select(func.count(User.id)).where(User.created_at >= thirty_days_ago)
    )
    new_users_30d = new_users_30d.scalar() or 0
    
    users_by_role = await db.execute(
        select(User.role, func.count(User.id)).group_by(User.role)
    )
    users_by_role = {row[0]: row[1] for row in users_by_role.fetchall()}
    
    # Request statistics
    total_requests = await db.execute(select(func.count(HelpRequest.id)))
    total_requests = total_requests.scalar() or 0
    
    requests_by_status = await db.execute(
        select(HelpRequest.status, func.count(HelpRequest.id)).group_by(HelpRequest.status)
    )
    requests_by_status = {row[0]: row[1] for row in requests_by_status.fetchall()}
    
    requests_by_parish = await db.execute(
        select(HelpRequest.parish, func.count(HelpRequest.id))
        .where(HelpRequest.parish.isnot(None))
        .group_by(HelpRequest.parish)
    )
    requests_by_parish = {row[0]: row[1] for row in requests_by_parish.fetchall()}
    
    # Offer statistics
    total_offers = await db.execute(select(func.count(Offer.id)))
    total_offers = total_offers.scalar() or 0
    
    offers_by_status = await db.execute(
        select(Offer.status, func.count(Offer.id)).group_by(Offer.status)
    )
    offers_by_status = {row[0]: row[1] for row in offers_by_status.fetchall()}
    
    # Revenue statistics
    total_revenue = await db.execute(
        select(func.sum(PaymentTransaction.amount))
        .where(PaymentTransaction.status == 'completed')
    )
    total_revenue = total_revenue.scalar() or 0
    
    revenue_30d = await db.execute(
        select(func.sum(PaymentTransaction.amount))
        .where(
            PaymentTransaction.status == 'completed',
            PaymentTransaction.created_at >= thirty_days_ago
        )
    )
    revenue_30d = revenue_30d.scalar() or 0
    
    revenue_by_type = await db.execute(
        select(PaymentTransaction.payment_type, func.sum(PaymentTransaction.amount))
        .where(PaymentTransaction.status == 'completed')
        .group_by(PaymentTransaction.payment_type)
    )
    revenue_by_type = {row[0]: float(row[1]) if row[1] else 0 for row in revenue_by_type.fetchall()}
    
    # Subscription statistics
    active_subscriptions = await db.execute(
        select(func.count(Subscription.id)).where(Subscription.status == 'active')
    )
    active_subscriptions = active_subscriptions.scalar() or 0
    
    # Recent transactions
    recent_transactions = await db.execute(
        select(PaymentTransaction)
        .order_by(PaymentTransaction.created_at.desc())
        .limit(10)
    )
    recent_transactions = recent_transactions.scalars().all()
    
    return {
        "users": {
            "total": total_users,
            "new_last_30_days": new_users_30d,
            "by_role": users_by_role
        },
        "requests": {
            "total": total_requests,
            "by_status": requests_by_status,
            "by_parish": requests_by_parish
        },
        "offers": {
            "total": total_offers,
            "by_status": offers_by_status
        },
        "revenue": {
            "total": float(total_revenue),
            "last_30_days": float(revenue_30d),
            "by_type": revenue_by_type,
            "active_subscriptions": active_subscriptions
        },
        "recent_transactions": [
            {
                "id": t.id,
                "amount": t.amount,
                "payment_type": t.payment_type,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None
            }
            for t in recent_transactions
        ]
    }

# ============== JAMAICA PARISHES ==============

@app.get("/api/parishes")
async def get_parishes():
    """Get all Jamaica parishes"""
    return {"parishes": JAMAICA_PARISHES}

@app.get("/api/parishes/{parish_id}")
async def get_parish(parish_id: str):
    """Get a specific parish by ID"""
    parish = next((p for p in JAMAICA_PARISHES if p['id'] == parish_id), None)
    if not parish:
        raise HTTPException(status_code=404, detail="Parish not found")
    return parish

@app.get("/api/requests/parish/{parish_id}")
async def get_requests_by_parish(parish_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get all requests in a specific parish"""
    result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .where(HelpRequest.parish == parish_id)
        .order_by(HelpRequest.is_featured.desc(), HelpRequest.created_at.desc())
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "is_featured": r.is_featured,
            "parish": r.parish,
            "latitude": r.latitude,
            "longitude": r.longitude,
            "user_id": r.user_id,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "User": {
                "id": r.user.id,
                "name": r.user.name
            } if r.user else None
        }
        for r in requests
    ]

# ============== NOTIFICATIONS ==============

@app.get("/api/notifications")
async def get_notifications(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get user notifications based on their role and activity"""
    notifications = []
    
    if current_user.role == 'user':
        # Get offers on user's requests
        result = await db.execute(
            select(Offer)
            .options(selectinload(Offer.request), selectinload(Offer.user))
            .join(HelpRequest)
            .where(HelpRequest.user_id == current_user.id)
            .order_by(Offer.created_at.desc())
            .limit(20)
        )
        offers = result.scalars().all()
        
        for offer in offers:
            notifications.append({
                "id": f"offer_{offer.id}",
                "type": "offer_received",
                "title": f"New offer on '{offer.request.title}'" if offer.request else "New offer received",
                "message": f"{offer.user.name if offer.user else 'Someone'} offered to help",
                "status": offer.status,
                "created_at": offer.created_at.isoformat() if offer.created_at else None,
                "link": f"/requests/{offer.request_id}"
            })
    
    elif current_user.role == 'volunteer':
        # Get updates on volunteer's offers
        result = await db.execute(
            select(Offer)
            .options(selectinload(Offer.request))
            .where(Offer.user_id == current_user.id)
            .order_by(Offer.updated_at.desc())
            .limit(20)
        )
        offers = result.scalars().all()
        
        for offer in offers:
            if offer.status in ['accepted', 'rejected']:
                notifications.append({
                    "id": f"offer_{offer.id}",
                    "type": f"offer_{offer.status}",
                    "title": f"Offer {offer.status}",
                    "message": f"Your offer for '{offer.request.title}' was {offer.status}" if offer.request else f"Your offer was {offer.status}",
                    "status": offer.status,
                    "created_at": offer.updated_at.isoformat() if offer.updated_at else None,
                    "link": f"/offers"
                })
    
    elif current_user.role == 'admin':
        # Admin sees recent activity
        result = await db.execute(
            select(HelpRequest)
            .order_by(HelpRequest.created_at.desc())
            .limit(10)
        )
        requests = result.scalars().all()
        
        for req in requests:
            notifications.append({
                "id": f"request_{req.id}",
                "type": "new_request",
                "title": "New help request",
                "message": req.title,
                "status": req.status,
                "created_at": req.created_at.isoformat() if req.created_at else None,
                "link": f"/admin-dashboard"
            })
    
    return {"notifications": notifications, "unread_count": len(notifications)}

# ============== LIVE MAP DATA ==============

@app.get("/api/map/data")
async def get_map_data(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get real-time map data for users and requests"""
    
    # Get users with location data
    users_result = await db.execute(
        select(User).where(
            User.is_active == True,
            User.parish.isnot(None)
        )
    )
    users = users_result.scalars().all()
    
    # Get active requests
    requests_result = await db.execute(
        select(HelpRequest)
        .options(selectinload(HelpRequest.user))
        .where(
            HelpRequest.status.in_(['pending', 'accepted']),
            HelpRequest.parish.isnot(None)
        )
        .order_by(HelpRequest.created_at.desc())
    )
    requests = requests_result.scalars().all()
    
    # Get active volunteer locations (updated in last 5 minutes)
    five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
    
    try:
        locations_result = await db.execute(
            select(VolunteerLocation)
            .options(selectinload(VolunteerLocation.user))
            .where(
                VolunteerLocation.is_active == True,
                VolunteerLocation.last_updated >= five_minutes_ago
            )
        )
        active_locations = locations_result.scalars().all()
    except Exception as e:
        print(f"Error fetching volunteer locations: {e}")
        active_locations = []
    
    return {
        "users": [
            {
                "id": u.id,
                "name": u.name,
                "role": u.role,
                "parish": u.parish,
                "latitude": u.latitude,
                "longitude": u.longitude,
                "is_verified": u.is_verified,
                "avatar_url": u.avatar_url
            }
            for u in users
        ],
        "requests": [
            {
                "id": r.id,
                "title": r.title,
                "status": r.status,
                "parish": r.parish,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "user_name": r.user.name if r.user else "Unknown",
                "is_featured": r.is_featured
            }
            for r in requests
        ],
        "live_volunteers": [
            {
                "id": loc.user.id,
                "name": loc.user.name,
                "latitude": loc.latitude,
                "longitude": loc.longitude,
                "accuracy": loc.accuracy,
                "is_verified": loc.user.is_verified if loc.user else False,
                "avatar_url": loc.user.avatar_url if loc.user else None,
                "last_updated": loc.last_updated.isoformat() if loc.last_updated else None
            }
            for loc in active_locations if loc.user
        ]
    }

# ============== VOLUNTEER LOCATION TRACKING ==============

class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None

class LocationToggle(BaseModel):
    is_active: bool

@app.post("/api/volunteer/location")
async def update_volunteer_location(
    data: LocationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update volunteer's real-time location"""
    
    if current_user.role != 'volunteer' and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Only volunteers can share location")
    
    # Check if volunteer has an existing active location record
    result = await db.execute(
        select(VolunteerLocation).where(
            VolunteerLocation.user_id == current_user.id,
            VolunteerLocation.is_active == True
        )
    )
    existing_location = result.scalar_one_or_none()
    
    if existing_location:
        # Update existing location
        existing_location.latitude = data.latitude
        existing_location.longitude = data.longitude
        existing_location.accuracy = data.accuracy
        existing_location.last_updated = datetime.utcnow()
    else:
        # Create new location record
        new_location = VolunteerLocation(
            user_id=current_user.id,
            latitude=data.latitude,
            longitude=data.longitude,
            accuracy=data.accuracy,
            is_active=True
        )
        db.add(new_location)
    
    # Also update user's primary location
    current_user.latitude = data.latitude
    current_user.longitude = data.longitude
    
    await db.commit()
    
    # Broadcast location update to all connected clients
    await manager.broadcast({
        "type": "volunteer_location_update",
        "data": {
            "volunteer_id": current_user.id,
            "name": current_user.name,
            "latitude": data.latitude,
            "longitude": data.longitude,
            "accuracy": data.accuracy,
            "is_verified": current_user.is_verified,
            "avatar_url": current_user.avatar_url
        }
    })
    
    return {"success": True, "message": "Location updated"}

@app.post("/api/volunteer/location/toggle")
async def toggle_location_sharing(
    data: LocationToggle,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Toggle location sharing on/off"""
    
    if current_user.role != 'volunteer' and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Only volunteers can toggle location sharing")
    
    # Find existing location record
    result = await db.execute(
        select(VolunteerLocation).where(
            VolunteerLocation.user_id == current_user.id
        ).order_by(VolunteerLocation.created_at.desc())
    )
    location = result.scalar_one_or_none()
    
    if location:
        location.is_active = data.is_active
        await db.commit()
    
    # If turning off, broadcast removal
    if not data.is_active:
        await manager.broadcast({
            "type": "volunteer_location_removed",
            "data": {
                "volunteer_id": current_user.id
            }
        })
    
    return {"success": True, "is_active": data.is_active}

@app.get("/api/volunteer/location/status")
async def get_location_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current location sharing status"""
    
    result = await db.execute(
        select(VolunteerLocation).where(
            VolunteerLocation.user_id == current_user.id,
            VolunteerLocation.is_active == True
        )
    )
    location = result.scalar_one_or_none()
    
    return {
        "is_sharing": location is not None,
        "latitude": location.latitude if location else None,
        "longitude": location.longitude if location else None,
        "last_updated": location.last_updated.isoformat() if location and location.last_updated else None
    }


@app.post("/api/user/location")
async def update_user_location(
    data: LocationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user's real-time location for sharing with volunteers"""
    
    # Update user's primary location
    current_user.latitude = data.latitude
    current_user.longitude = data.longitude
    
    await db.commit()
    
    # Broadcast location update to volunteers who have accepted this user's requests
    result = await db.execute(
        select(Offer).where(
            Offer.status == 'accepted'
        ).options(selectinload(Offer.request))
    )
    offers = result.scalars().all()
    
    # Find volunteers who accepted this user's requests
    for offer in offers:
        if offer.request and offer.request.user_id == current_user.id:
            await manager.send_to_user(offer.user_id, {
                "type": "user_location_update",
                "data": {
                    "user_id": current_user.id,
                    "name": current_user.name,
                    "latitude": data.latitude,
                    "longitude": data.longitude,
                    "avatar_url": current_user.avatar_url
                }
            })
    
    return {"success": True, "message": "Location updated"}


@app.get("/api/map/live-volunteers")
async def get_live_volunteers(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all currently active volunteer locations"""
    
    five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
    
    try:
        result = await db.execute(
            select(VolunteerLocation)
            .options(selectinload(VolunteerLocation.user))
            .where(
                VolunteerLocation.is_active == True,
                VolunteerLocation.last_updated >= five_minutes_ago
            )
        )
        locations = result.scalars().all()
    except Exception as e:
        print(f"Error fetching live volunteers: {e}")
        locations = []
    
    return {
        "volunteers": [
            {
                "id": loc.user.id,
                "name": loc.user.name,
                "latitude": loc.latitude,
                "longitude": loc.longitude,
                "accuracy": loc.accuracy,
                "is_verified": loc.user.is_verified if loc.user else False,
                "avatar_url": loc.user.avatar_url if loc.user else None,
                "parish": loc.user.parish if loc.user else None,
                "last_updated": loc.last_updated.isoformat() if loc.last_updated else None
            }
            for loc in locations if loc.user
        ],
        "count": len(locations)
    }

# ============== VOLUNTEER TRAINING ==============

@app.get("/api/volunteer/my-requests")
async def get_volunteer_accepted_requests(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get requests that this volunteer has accepted/offered to help with"""
    
    if current_user.role not in ['volunteer', 'admin']:
        raise HTTPException(status_code=403, detail="Only volunteers can access this")
    
    # Get offers made by this volunteer
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.request))
        .where(
            Offer.user_id == current_user.id,
            Offer.status.in_(['pending', 'accepted'])
        )
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    accepted_requests = []
    for offer in offers:
        if offer.request:
            accepted_requests.append({
                "id": offer.request.id,
                "title": offer.request.title,
                "description": offer.request.description,
                "status": offer.request.status,
                "parish": offer.request.parish,
                "budget": offer.request.budget,
                "latitude": offer.request.latitude,
                "longitude": offer.request.longitude,
                "user_id": offer.request.user_id,
                "user_name": offer.request.user.name if offer.request.user else "User",
                "created_at": offer.request.created_at.isoformat() if offer.request.created_at else None,
                "offer_id": offer.id,
                "offer_status": offer.status
            })
    
    return accepted_requests

@app.post("/api/offers/{offer_id}/complete")
async def complete_offer(offer_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Mark an offer as completed - volunteer finished helping"""
    
    result = await db.execute(
        select(Offer)
        .options(selectinload(Offer.request))
        .where(Offer.id == offer_id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    if offer.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    offer.status = 'completed'
    
    # Also update the request status
    if offer.request:
        offer.request.status = 'completed'
    
    # Award points to volunteer
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    if stats:
        stats.requests_completed += 1
        stats.points += POINT_VALUES['request_completed']
        # Check for level up
        for i, threshold in enumerate(LEVEL_THRESHOLDS):
            if stats.points >= threshold:
                stats.level = i + 1
    
    await db.commit()
    
    return {"success": True, "message": "Request marked as completed"}

@app.get("/api/volunteer/training-status")
async def get_training_status(current_user: User = Depends(get_current_user)):
    """Get volunteer training/verification status"""
    if current_user.is_verified:
        return {"status": "verified"}
    elif current_user.role == 'volunteer':
        return {"status": "in_progress"}
    return {"status": "not_started"}

@app.post("/api/volunteer/complete-training")
async def complete_training(data: dict, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Complete volunteer training and get verified"""
    score = data.get('score', 0)
    
    if score < 80:
        raise HTTPException(status_code=400, detail="Score must be 80% or higher to pass")
    
    # Update user to verified volunteer
    current_user.is_verified = True
    if current_user.role == 'user':
        current_user.role = 'volunteer'
    
    await db.commit()
    
    return {
        "success": True,
        "message": "Congratulations! You are now a verified volunteer!",
        "is_verified": True
    }

# ============== CHAT ENDPOINT ==============

@app.post("/api/chat")
async def chat(data: ChatRequest, db: AsyncSession = Depends(get_db)):
    if not EMERGENT_LLM_KEY:
        raise HTTPException(status_code=500, detail="LLM key not configured")
    
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    
    session_id = data.session_id or str(uuid.uuid4())
    
    chat_instance = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message="You are Jamaica Care's friendly AI assistant. Help users with questions about the platform - creating help requests, volunteering, finding assistance, and general navigation. Be concise, supportive, and provide clear next steps. Keep responses under 3 sentences unless more detail is needed."
    ).with_model("openai", "gpt-4o-mini")
    
    try:
        user_message = UserMessage(text=data.message)
        response = await chat_instance.send_message(user_message)
        
        chat_msg = ChatMessage(
            session_id=session_id,
            role='user',
            content=data.message
        )
        db.add(chat_msg)
        
        assistant_msg = ChatMessage(
            session_id=session_id,
            role='assistant',
            content=response
        )
        db.add(assistant_msg)
        await db.commit()
        
        return {"reply": response, "session_id": session_id}
    except Exception as e:
        return {"reply": f"I'm having trouble responding right now. Please try again or contact support.", "session_id": session_id}

# ============== LEADERBOARD & GAMIFICATION ==============

async def get_or_create_volunteer_stats(user_id: str, db: AsyncSession) -> VolunteerStats:
    """Get or create volunteer stats for a user"""
    result = await db.execute(select(VolunteerStats).where(VolunteerStats.user_id == user_id))
    stats = result.scalar_one_or_none()
    
    if not stats:
        stats = VolunteerStats(user_id=user_id)
        db.add(stats)
        await db.commit()
        await db.refresh(stats)
    
    return stats

def calculate_level(points: int) -> int:
    """Calculate level based on points"""
    for i, threshold in enumerate(LEVEL_THRESHOLDS):
        if points < threshold:
            return max(1, i)
    return len(LEVEL_THRESHOLDS)

async def award_points(user_id: str, action: str, db: AsyncSession) -> dict:
    """Award points to a volunteer for an action"""
    if action not in POINT_VALUES:
        return {"points_awarded": 0}
    
    points = POINT_VALUES[action]
    stats = await get_or_create_volunteer_stats(user_id, db)
    
    stats.total_points += points
    old_level = stats.level
    stats.level = calculate_level(stats.total_points)
    stats.last_activity = datetime.utcnow()
    
    # Check for badge unlocks
    badges = json.loads(stats.badges) if stats.badges else []
    new_badges = []
    
    if action == 'request_completed':
        stats.requests_completed += 1
        if stats.requests_completed == 1 and 'first_helper' not in badges:
            badges.append('first_helper')
            new_badges.append(BADGES['first_helper'])
        if stats.requests_completed >= 10 and 'helper_10' not in badges:
            badges.append('helper_10')
            new_badges.append(BADGES['helper_10'])
        if stats.requests_completed >= 50 and 'helper_50' not in badges:
            badges.append('helper_50')
            new_badges.append(BADGES['helper_50'])
        if stats.requests_completed >= 100 and 'helper_100' not in badges:
            badges.append('helper_100')
            new_badges.append(BADGES['helper_100'])
    
    if action == 'offer_accepted':
        stats.requests_accepted += 1
    
    if action == 'verified_volunteer' and 'verified' not in badges:
        badges.append('verified')
        new_badges.append(BADGES['verified'])
    
    # Level badges
    if stats.level >= 5 and 'level_5' not in badges:
        badges.append('level_5')
        new_badges.append(BADGES['level_5'])
    if stats.level >= 10 and 'level_10' not in badges:
        badges.append('level_10')
        new_badges.append(BADGES['level_10'])
    
    stats.badges = json.dumps(badges)
    await db.commit()
    
    return {
        "points_awarded": points,
        "total_points": stats.total_points,
        "level": stats.level,
        "level_up": stats.level > old_level,
        "new_badges": new_badges
    }

@app.get("/api/leaderboard")
async def get_leaderboard(
    parish: Optional[str] = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer leaderboard, optionally filtered by parish"""
    from sqlalchemy import func
    
    query = select(
        VolunteerStats,
        User.name,
        User.avatar_url,
        User.parish,
        User.is_verified
    ).join(User, VolunteerStats.user_id == User.id).where(User.is_active == True)
    
    if parish:
        query = query.where(User.parish == parish)
    
    query = query.order_by(VolunteerStats.total_points.desc()).limit(limit)
    
    result = await db.execute(query)
    rows = result.fetchall()
    
    leaderboard = []
    for i, row in enumerate(rows, 1):
        stats, name, avatar_url, user_parish, is_verified = row
        badges = json.loads(stats.badges) if stats.badges else []
        
        leaderboard.append({
            "rank": i,
            "user_id": stats.user_id,
            "name": name,
            "avatar_url": avatar_url,
            "parish": user_parish,
            "is_verified": is_verified,
            "total_points": stats.total_points,
            "level": stats.level,
            "requests_completed": stats.requests_completed,
            "badges": badges,
            "badge_count": len(badges)
        })
    
    return {"leaderboard": leaderboard, "parish_filter": parish}

@app.get("/api/leaderboard/parish-stats")
async def get_parish_leaderboard(db: AsyncSession = Depends(get_db)):
    """Get aggregated stats by parish"""
    from sqlalchemy import func
    
    result = await db.execute(
        select(
            User.parish,
            func.count(VolunteerStats.id).label('volunteer_count'),
            func.sum(VolunteerStats.total_points).label('total_points'),
            func.sum(VolunteerStats.requests_completed).label('requests_completed')
        )
        .join(VolunteerStats, User.id == VolunteerStats.user_id)
        .where(User.parish.isnot(None), User.is_active == True)
        .group_by(User.parish)
        .order_by(func.sum(VolunteerStats.total_points).desc())
    )
    
    parishes = []
    for row in result.fetchall():
        parish_info = next((p for p in JAMAICA_PARISHES if p['id'] == row[0]), None)
        parishes.append({
            "parish_id": row[0],
            "parish_name": parish_info['name'] if parish_info else row[0],
            "region": parish_info['region'] if parish_info else 'Unknown',
            "volunteer_count": row[1] or 0,
            "total_points": int(row[2] or 0),
            "requests_completed": int(row[3] or 0)
        })
    
    return {"parishes": parishes}

@app.get("/api/volunteers/{user_id}/stats")
async def get_volunteer_stats(user_id: str, db: AsyncSession = Depends(get_db)):
    """Get detailed stats for a specific volunteer"""
    stats = await get_or_create_volunteer_stats(user_id, db)
    
    # Get user info
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    badges = json.loads(stats.badges) if stats.badges else []
    badge_details = [BADGES.get(b, {}) for b in badges]
    
    # Calculate progress to next level
    current_level_points = LEVEL_THRESHOLDS[min(stats.level - 1, len(LEVEL_THRESHOLDS) - 1)]
    next_level_points = LEVEL_THRESHOLDS[min(stats.level, len(LEVEL_THRESHOLDS) - 1)]
    progress_percent = ((stats.total_points - current_level_points) / (next_level_points - current_level_points)) * 100 if next_level_points > current_level_points else 100
    
    # Get rank
    rank_result = await db.execute(
        select(func.count(VolunteerStats.id))
        .where(VolunteerStats.total_points > stats.total_points)
    )
    rank = (rank_result.scalar() or 0) + 1
    
    return {
        "user_id": user_id,
        "name": user.name,
        "avatar_url": user.avatar_url,
        "parish": user.parish,
        "is_verified": user.is_verified,
        "total_points": stats.total_points,
        "level": stats.level,
        "requests_completed": stats.requests_completed,
        "requests_accepted": stats.requests_accepted,
        "current_streak": stats.current_streak,
        "longest_streak": stats.longest_streak,
        "badges": badge_details,
        "badge_ids": badges,
        "rank": rank,
        "level_progress": min(100, max(0, progress_percent)),
        "points_to_next_level": max(0, next_level_points - stats.total_points)
    }

@app.get("/api/badges")
async def get_all_badges():
    """Get all available badges"""
    return {"badges": BADGES}

# ============== ENHANCED WEBHOOK HANDLERS ==============

@app.post("/api/webhooks/stripe")
async def enhanced_stripe_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Enhanced Stripe webhook handler for subscriptions"""
    import stripe
    
    body = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    
    # For testing without signature verification
    try:
        payload = json.loads(body)
    except:
        raise HTTPException(status_code=400, detail="Invalid payload")
    
    event_type = payload.get("type", "")
    data = payload.get("data", {}).get("object", {})
    
    # Handle different event types
    if event_type == "checkout.session.completed":
        session_id = data.get("id")
        payment_status = data.get("payment_status")
        
        if payment_status == "paid":
            result = await db.execute(
                select(PaymentTransaction).where(PaymentTransaction.session_id == session_id)
            )
            transaction = result.scalar_one_or_none()
            
            if transaction and transaction.status != "completed":
                transaction.status = "completed"
                
                # Activate subscription if applicable
                metadata = json.loads(transaction.extra_data) if transaction.extra_data else {}
                plan_id = metadata.get("plan_id", "")
                
                if "premium" in plan_id:
                    # Check for existing active subscription
                    existing = await db.execute(
                        select(Subscription).where(
                            Subscription.user_id == transaction.user_id,
                            Subscription.status == "active"
                        )
                    )
                    existing_sub = existing.scalar_one_or_none()
                    
                    if existing_sub:
                        # Extend existing subscription
                        days = 30 if "monthly" in plan_id else 365
                        existing_sub.current_period_end = existing_sub.current_period_end + timedelta(days=days)
                    else:
                        # Create new subscription
                        subscription = Subscription(
                            user_id=transaction.user_id,
                            plan_id=plan_id,
                            status="active",
                            payment_provider="stripe",
                            provider_subscription_id=session_id,
                            current_period_start=datetime.utcnow(),
                            current_period_end=datetime.utcnow() + timedelta(days=30 if "monthly" in plan_id else 365)
                        )
                        db.add(subscription)
                
                await db.commit()
    
    elif event_type == "customer.subscription.updated":
        sub_id = data.get("id")
        status = data.get("status")
        
        result = await db.execute(
            select(Subscription).where(Subscription.provider_subscription_id == sub_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            if status == "active":
                subscription.status = "active"
            elif status in ["canceled", "unpaid"]:
                subscription.status = "cancelled"
            elif status == "past_due":
                subscription.status = "expired"
            
            await db.commit()
    
    elif event_type == "customer.subscription.deleted":
        sub_id = data.get("id")
        
        result = await db.execute(
            select(Subscription).where(Subscription.provider_subscription_id == sub_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            subscription.status = "cancelled"
            await db.commit()
    
    elif event_type == "invoice.payment_succeeded":
        # Handle recurring payment success
        sub_id = data.get("subscription")
        
        if sub_id:
            result = await db.execute(
                select(Subscription).where(Subscription.provider_subscription_id == sub_id)
            )
            subscription = result.scalar_one_or_none()
            
            if subscription:
                # Extend subscription period
                days = 30 if "monthly" in subscription.plan_id else 365
                subscription.current_period_end = datetime.utcnow() + timedelta(days=days)
                subscription.status = "active"
                await db.commit()
    
    elif event_type == "invoice.payment_failed":
        # Handle failed payment
        sub_id = data.get("subscription")
        
        if sub_id:
            result = await db.execute(
                select(Subscription).where(Subscription.provider_subscription_id == sub_id)
            )
            subscription = result.scalar_one_or_none()
            
            if subscription:
                subscription.status = "expired"
                await db.commit()
    
    return {"received": True, "type": event_type}

@app.post("/api/webhooks/paypal")
async def enhanced_paypal_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Enhanced PayPal webhook handler"""
    try:
        body = await request.body()
        payload = json.loads(body)
    except:
        raise HTTPException(status_code=400, detail="Invalid payload")
    
    event_type = payload.get("event_type", "")
    resource = payload.get("resource", {})
    
    if event_type == "PAYMENT.CAPTURE.COMPLETED":
        # Payment completed
        order_id = resource.get("supplementary_data", {}).get("related_ids", {}).get("order_id")
        
        if order_id:
            result = await db.execute(
                select(PaymentTransaction).where(PaymentTransaction.session_id == order_id)
            )
            transaction = result.scalar_one_or_none()
            
            if transaction and transaction.status != "completed":
                transaction.status = "completed"
                await db.commit()
    
    elif event_type == "BILLING.SUBSCRIPTION.ACTIVATED":
        # Subscription activated
        sub_id = resource.get("id")
        
        result = await db.execute(
            select(Subscription).where(Subscription.provider_subscription_id == sub_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            subscription.status = "active"
            await db.commit()
    
    elif event_type == "BILLING.SUBSCRIPTION.CANCELLED":
        sub_id = resource.get("id")
        
        result = await db.execute(
            select(Subscription).where(Subscription.provider_subscription_id == sub_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            subscription.status = "cancelled"
            await db.commit()
    
    elif event_type == "BILLING.SUBSCRIPTION.SUSPENDED":
        sub_id = resource.get("id")
        
        result = await db.execute(
            select(Subscription).where(Subscription.provider_subscription_id == sub_id)
        )
        subscription = result.scalar_one_or_none()
        
        if subscription:
            subscription.status = "expired"
            await db.commit()
    
    return {"received": True, "type": event_type}

# Contact endpoint
class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    subject: Optional[str] = None
    message: str

@app.post("/api/contact")
async def contact(data: ContactRequest, db: AsyncSession = Depends(get_db)):
    # Store contact message (could be used for admin to review later)
    # For now, just acknowledge receipt
    return {
        "success": True,
        "message": "Thank you for your message! We'll get back to you within 24-48 hours."
    }

# ============== WebSocket Endpoints ==============

@app.websocket("/api/ws/notifications/{user_id}")
async def websocket_notifications(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time notifications"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive, listen for any client messages
            data = await websocket.receive_text()
            # Echo back acknowledgment
            await websocket.send_json({"type": "ack", "message": "received"})
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        manager.disconnect(websocket, user_id)

@app.post("/api/notifications/send")
async def send_notification(
    user_id: str,
    notification_type: str,
    title: str,
    message: str,
    link: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Send a notification to a user (admin only)"""
    if current_user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    notification = {
        "id": str(uuid.uuid4()),
        "type": notification_type,
        "title": title,
        "message": message,
        "link": link,
        "read": False,
        "created_at": datetime.utcnow().isoformat()
    }
    
    await manager.send_to_user(user_id, notification)
    return {"success": True, "notification": notification}

@app.post("/api/notifications/broadcast")
async def broadcast_notification(
    notification_type: str,
    title: str,
    message: str,
    parish: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Broadcast notification to all users or a specific parish (admin only)"""
    if current_user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    notification = {
        "id": str(uuid.uuid4()),
        "type": notification_type,
        "title": title,
        "message": message,
        "read": False,
        "created_at": datetime.utcnow().isoformat()
    }
    
    if parish:
        await manager.send_to_parish(parish, notification, db)
    else:
        await manager.broadcast(notification)
    
    return {"success": True, "notification": notification}

# Helper function to notify on new request
async def notify_new_request(request_data: dict, parish: str, db: AsyncSession):
    """Notify volunteers in the parish about a new help request"""
    notification = {
        "id": str(uuid.uuid4()),
        "type": "request",
        "title": "New Help Request",
        "message": f"Someone in {parish} needs help: {request_data.get('title', 'Help needed')}",
        "link": f"/request-details/{request_data.get('id')}",
        "data": {"request_id": request_data.get('id')},
        "read": False,
        "created_at": datetime.utcnow().isoformat()
    }
    await manager.send_to_parish(parish, notification, db)

# Helper function to notify on offer accepted
async def notify_offer_accepted(user_id: str, request_title: str, volunteer_name: str):
    """Notify user that a volunteer has offered to help"""
    notification = {
        "id": str(uuid.uuid4()),
        "type": "offer",
        "title": "Volunteer Offer Received!",
        "message": f"{volunteer_name} has offered to help with: {request_title}",
        "link": "/offers",
        "read": False,
        "created_at": datetime.utcnow().isoformat()
    }
    await manager.send_to_user(user_id, notification)

# ============== REVIEW SYSTEM ==============

class ReviewCreate(BaseModel):
    reviewee_id: str
    request_id: Optional[str] = None
    rating: int
    comment: Optional[str] = None

@app.post("/api/reviews")
async def create_review(
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a review for a user or volunteer after interaction"""
    # Validate rating
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    # Get the reviewee
    result = await db.execute(select(User).where(User.id == data.reviewee_id))
    reviewee = result.scalar_one_or_none()
    if not reviewee:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Determine review type based on roles
    if current_user.role in ['user'] and reviewee.role == 'volunteer':
        review_type = 'user_to_volunteer'
    elif current_user.role == 'volunteer' and reviewee.role in ['user']:
        review_type = 'volunteer_to_user'
    else:
        review_type = 'user_to_volunteer'  # Default
    
    # Check if already reviewed this user for this request
    if data.request_id:
        existing = await db.execute(
            select(Review).where(
                Review.reviewer_id == current_user.id,
                Review.reviewee_id == data.reviewee_id,
                Review.request_id == data.request_id
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="You have already reviewed this interaction")
    
    # Create review
    review = Review(
        reviewer_id=current_user.id,
        reviewee_id=data.reviewee_id,
        request_id=data.request_id,
        rating=data.rating,
        comment=sanitize_input(data.comment) if data.comment else None,
        review_type=review_type
    )
    
    db.add(review)
    await db.commit()
    await db.refresh(review)
    
    return {
        "id": review.id,
        "rating": review.rating,
        "comment": review.comment,
        "review_type": review.review_type,
        "created_at": review.created_at.isoformat()
    }

@app.get("/api/reviews/user/{user_id}")
async def get_user_reviews(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get all reviews for a specific user"""
    result = await db.execute(
        select(Review).where(Review.reviewee_id == user_id).order_by(Review.created_at.desc())
    )
    reviews = result.scalars().all()
    
    # Get reviewer names
    review_list = []
    for review in reviews:
        reviewer_result = await db.execute(select(User.name, User.avatar_url).where(User.id == review.reviewer_id))
        reviewer = reviewer_result.first()
        
        review_list.append({
            "id": review.id,
            "rating": review.rating,
            "comment": review.comment,
            "review_type": review.review_type,
            "reviewer_name": reviewer.name if reviewer else "Anonymous",
            "reviewer_avatar": reviewer.avatar_url if reviewer else None,
            "created_at": review.created_at.isoformat()
        })
    
    # Calculate average rating
    if reviews:
        avg_rating = sum(r.rating for r in reviews) / len(reviews)
    else:
        avg_rating = 0
    
    return {
        "reviews": review_list,
        "total_reviews": len(reviews),
        "average_rating": round(avg_rating, 1)
    }

@app.get("/api/reviews/my-reviews")
async def get_my_reviews(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get reviews I've given and received"""
    # Reviews I've received
    received_result = await db.execute(
        select(Review).where(Review.reviewee_id == current_user.id).order_by(Review.created_at.desc())
    )
    received = received_result.scalars().all()
    
    # Reviews I've given
    given_result = await db.execute(
        select(Review).where(Review.reviewer_id == current_user.id).order_by(Review.created_at.desc())
    )
    given = given_result.scalars().all()
    
    # Format received reviews
    received_list = []
    for review in received:
        reviewer_result = await db.execute(select(User.name).where(User.id == review.reviewer_id))
        reviewer = reviewer_result.scalar_one_or_none()
        received_list.append({
            "id": review.id,
            "rating": review.rating,
            "comment": review.comment,
            "reviewer_name": reviewer or "Anonymous",
            "created_at": review.created_at.isoformat()
        })
    
    # Calculate my average rating
    if received:
        avg_rating = sum(r.rating for r in received) / len(received)
    else:
        avg_rating = 0
    
    return {
        "received": received_list,
        "given_count": len(given),
        "total_received": len(received),
        "average_rating": round(avg_rating, 1)
    }

# ============== IN-APP MESSAGING ENDPOINTS ==============

class MessageCreate(BaseModel):
    recipient_id: str
    content: str
    request_id: Optional[str] = None

@app.post("/api/messages")
async def send_message(
    data: MessageCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a message to another user"""
    # Find or create conversation
    result = await db.execute(
        select(Conversation).where(
            or_(
                and_(Conversation.participant_1_id == current_user.id, Conversation.participant_2_id == data.recipient_id),
                and_(Conversation.participant_1_id == data.recipient_id, Conversation.participant_2_id == current_user.id)
            )
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        conversation = Conversation(
            participant_1_id=current_user.id,
            participant_2_id=data.recipient_id,
            request_id=data.request_id
        )
        db.add(conversation)
        await db.flush()
    
    # Create message
    message = Message(
        conversation_id=conversation.id,
        sender_id=current_user.id,
        content=data.content
    )
    db.add(message)
    
    # Update conversation timestamp
    conversation.last_message_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(message)
    
    # Get recipient for notification
    recipient_result = await db.execute(select(User).where(User.id == data.recipient_id))
    recipient = recipient_result.scalar_one_or_none()
    
    if recipient and recipient.email:
        background_tasks.add_task(
            send_new_message_notification,
            recipient.email,
            recipient.name,
            current_user.name,
            data.content,
            conversation.id
        )
    
    return {
        "id": message.id,
        "conversation_id": conversation.id,
        "content": message.content,
        "created_at": message.created_at.isoformat()
    }

@app.get("/api/messages/conversations")
async def get_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all conversations for current user"""
    result = await db.execute(
        select(Conversation).where(
            or_(
                Conversation.participant_1_id == current_user.id,
                Conversation.participant_2_id == current_user.id
            )
        ).order_by(Conversation.last_message_at.desc())
    )
    conversations = result.scalars().all()
    
    conversation_list = []
    for conv in conversations:
        # Get the other participant
        other_id = conv.participant_2_id if conv.participant_1_id == current_user.id else conv.participant_1_id
        other_result = await db.execute(select(User).where(User.id == other_id))
        other_user = other_result.scalar_one_or_none()
        
        # Get unread count
        unread_result = await db.execute(
            select(Message).where(
                Message.conversation_id == conv.id,
                Message.sender_id != current_user.id,
                Message.is_read == False
            )
        )
        unread_count = len(unread_result.scalars().all())
        
        # Get last message
        last_msg_result = await db.execute(
            select(Message).where(Message.conversation_id == conv.id).order_by(Message.created_at.desc()).limit(1)
        )
        last_message = last_msg_result.scalar_one_or_none()
        
        conversation_list.append({
            "id": conv.id,
            "other_user": {
                "id": other_user.id if other_user else None,
                "name": other_user.name if other_user else "Unknown",
                "avatar_url": other_user.avatar_url if other_user else None
            },
            "last_message": last_message.content[:50] + "..." if last_message and len(last_message.content) > 50 else (last_message.content if last_message else None),
            "last_message_at": conv.last_message_at.isoformat() if conv.last_message_at else None,
            "unread_count": unread_count
        })
    
    return {"conversations": conversation_list}

@app.get("/api/messages/conversation/{conversation_id}")
async def get_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all messages in a conversation"""
    # Verify user is participant
    conv_result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            or_(
                Conversation.participant_1_id == current_user.id,
                Conversation.participant_2_id == current_user.id
            )
        )
    )
    conversation = conv_result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get messages
    messages_result = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
    )
    messages = messages_result.scalars().all()
    
    # Mark messages as read
    for msg in messages:
        if msg.sender_id != current_user.id and not msg.is_read:
            msg.is_read = True
    await db.commit()
    
    return {
        "messages": [
            {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "content": msg.content,
                "is_read": msg.is_read,
                "created_at": msg.created_at.isoformat(),
                "is_mine": msg.sender_id == current_user.id
            }
            for msg in messages
        ]
    }

# ============== VOLUNTEER AVAILABILITY CALENDAR ==============

class AvailabilitySlot(BaseModel):
    day_of_week: int  # 0=Monday, 6=Sunday
    start_time: str  # HH:MM
    end_time: str  # HH:MM
    is_available: bool = True

@app.get("/api/volunteer/availability")
async def get_my_availability(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer's availability schedule"""
    result = await db.execute(
        select(VolunteerAvailability).where(VolunteerAvailability.user_id == current_user.id).order_by(VolunteerAvailability.day_of_week, VolunteerAvailability.start_time)
    )
    slots = result.scalars().all()
    
    return {
        "availability": [
            {
                "id": slot.id,
                "day_of_week": slot.day_of_week,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "is_available": slot.is_available
            }
            for slot in slots
        ]
    }

@app.post("/api/volunteer/availability")
async def set_availability(
    slots: List[AvailabilitySlot],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Set volunteer's availability schedule (replaces existing)"""
    # Delete existing availability
    await db.execute(
        VolunteerAvailability.__table__.delete().where(VolunteerAvailability.user_id == current_user.id)
    )
    
    # Add new slots
    for slot in slots:
        availability = VolunteerAvailability(
            user_id=current_user.id,
            day_of_week=slot.day_of_week,
            start_time=slot.start_time,
            end_time=slot.end_time,
            is_available=slot.is_available
        )
        db.add(availability)
    
    await db.commit()
    
    return {"success": True, "message": "Availability updated"}

@app.get("/api/volunteer/{volunteer_id}/availability")
async def get_volunteer_availability(
    volunteer_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific volunteer's availability (public)"""
    result = await db.execute(
        select(VolunteerAvailability).where(
            VolunteerAvailability.user_id == volunteer_id,
            VolunteerAvailability.is_available == True
        ).order_by(VolunteerAvailability.day_of_week, VolunteerAvailability.start_time)
    )
    slots = result.scalars().all()
    
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    return {
        "availability": [
            {
                "day": days[slot.day_of_week],
                "day_of_week": slot.day_of_week,
                "start_time": slot.start_time,
                "end_time": slot.end_time
            }
            for slot in slots
        ]
    }

# ============== BACKGROUND CHECK ==============

class BackgroundCheckSubmit(BaseModel):
    government_id_uploaded: bool = False
    police_record_uploaded: bool = False
    reference_1_name: Optional[str] = None
    reference_1_phone: Optional[str] = None
    reference_2_name: Optional[str] = None
    reference_2_phone: Optional[str] = None

@app.get("/api/volunteer/background-check")
async def get_background_check_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's background check status"""
    result = await db.execute(
        select(BackgroundCheck).where(BackgroundCheck.user_id == current_user.id)
    )
    check = result.scalar_one_or_none()
    
    if not check:
        return {"status": "not_started", "data": None}
    
    return {
        "status": check.status,
        "data": {
            "government_id_uploaded": check.government_id_uploaded,
            "police_record_uploaded": check.police_record_uploaded,
            "reference_1_name": check.reference_1_name,
            "reference_2_name": check.reference_2_name,
            "submitted_at": check.submitted_at.isoformat() if check.submitted_at else None,
            "completed_at": check.completed_at.isoformat() if check.completed_at else None
        }
    }

@app.post("/api/volunteer/background-check")
async def submit_background_check(
    data: BackgroundCheckSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Submit or update background check application"""
    result = await db.execute(
        select(BackgroundCheck).where(BackgroundCheck.user_id == current_user.id)
    )
    check = result.scalar_one_or_none()
    
    if not check:
        check = BackgroundCheck(user_id=current_user.id)
        db.add(check)
    
    check.government_id_uploaded = data.government_id_uploaded
    check.police_record_uploaded = data.police_record_uploaded
    check.reference_1_name = data.reference_1_name
    check.reference_1_phone = data.reference_1_phone
    check.reference_2_name = data.reference_2_name
    check.reference_2_phone = data.reference_2_phone
    
    # If all required fields are filled, mark as submitted
    if data.government_id_uploaded and data.police_record_uploaded and data.reference_1_name and data.reference_2_name:
        check.status = 'pending'
        check.submitted_at = datetime.utcnow()
    
    await db.commit()
    
    return {"success": True, "status": check.status}

@app.get("/api/admin/background-checks")
async def get_all_background_checks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Admin: Get all background check applications"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(BackgroundCheck).order_by(BackgroundCheck.submitted_at.desc())
    )
    checks = result.scalars().all()
    
    check_list = []
    for check in checks:
        user_result = await db.execute(select(User).where(User.id == check.user_id))
        user = user_result.scalar_one_or_none()
        check_list.append({
            "id": check.id,
            "user_id": check.user_id,
            "user_name": user.name if user else "Unknown",
            "user_email": user.email if user else None,
            "status": check.status,
            "government_id_uploaded": check.government_id_uploaded,
            "police_record_uploaded": check.police_record_uploaded,
            "submitted_at": check.submitted_at.isoformat() if check.submitted_at else None
        })
    
    return {"background_checks": check_list}

@app.put("/api/admin/background-checks/{check_id}")
async def update_background_check(
    check_id: str,
    status: str,
    admin_notes: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Admin: Approve or reject a background check"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(BackgroundCheck).where(BackgroundCheck.id == check_id))
    check = result.scalar_one_or_none()
    
    if not check:
        raise HTTPException(status_code=404, detail="Background check not found")
    
    check.status = status
    check.admin_notes = admin_notes
    if status in ['approved', 'rejected']:
        check.completed_at = datetime.utcnow()
    
    # If approved, mark volunteer as verified
    if status == 'approved':
        user_result = await db.execute(select(User).where(User.id == check.user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.is_verified = True
    
    await db.commit()
    
    return {"success": True, "status": check.status}

# ============== EMAIL VERIFICATION ==============

@app.post("/api/auth/resend-verification")
async def resend_verification_email(
    request: Request,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Resend email verification link"""
    if current_user.email_verified:
        return {"success": True, "message": "Email already verified"}
    
    # Generate new verification token
    token = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(hours=24)
    
    verification = EmailVerification(
        user_id=current_user.id,
        token=token,
        expires_at=expires_at
    )
    db.add(verification)
    await db.commit()
    
    frontend_url = request.headers.get('origin', 'https://jamaica-care.com')
    background_tasks.add_task(send_email_verification, current_user.email, current_user.name, token, frontend_url)
    
    return {"success": True, "message": "Verification email sent"}

@app.get("/api/auth/verify-email/{token}")
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    """Verify email address with token"""
    result = await db.execute(
        select(EmailVerification).where(
            EmailVerification.token == token,
            EmailVerification.verified_at == None
        )
    )
    verification = result.scalar_one_or_none()
    
    if not verification:
        raise HTTPException(status_code=400, detail="Invalid or expired verification link")
    
    if verification.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Verification link has expired. Please request a new one.")
    
    # Mark as verified
    verification.verified_at = datetime.utcnow()
    
    # Update user
    user_result = await db.execute(select(User).where(User.id == verification.user_id))
    user = user_result.scalar_one_or_none()
    if user:
        user.email_verified = True
    
    await db.commit()
    
    return {"success": True, "message": "Email verified successfully"}

# ============== REQUEST HISTORY EXPORT ==============

@app.get("/api/requests/export")
async def export_requests(
    format: str = "csv",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Export user's request history as CSV or JSON"""
    # Get user's requests
    if current_user.role == 'user':
        result = await db.execute(
            select(HelpRequest).where(HelpRequest.user_id == current_user.id).order_by(HelpRequest.created_at.desc())
        )
    else:
        # Volunteers/admins get all requests they've offered to help with
        offers_result = await db.execute(
            select(Offer.request_id).where(Offer.user_id == current_user.id)
        )
        request_ids = [r[0] for r in offers_result.fetchall()]
        result = await db.execute(
            select(HelpRequest).where(HelpRequest.id.in_(request_ids)).order_by(HelpRequest.created_at.desc())
        )
    
    requests = result.scalars().all()
    
    if format == "json":
        return {
            "requests": [
                {
                    "id": req.id,
                    "title": req.title,
                    "description": req.description,
                    "status": req.status,
                    "category": req.category,
                    "urgency": req.urgency,
                    "parish": req.parish,
                    "created_at": req.created_at.isoformat() if req.created_at else None
                }
                for req in requests
            ],
            "exported_at": datetime.utcnow().isoformat()
        }
    else:
        # CSV format
        import io
        import csv
        
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Title", "Description", "Status", "Category", "Urgency", "Parish", "Created At"])
        
        for req in requests:
            writer.writerow([
                req.id,
                req.title,
                req.description,
                req.status,
                req.category or "",
                req.urgency or "",
                req.parish or "",
                req.created_at.isoformat() if req.created_at else ""
            ])
        
        csv_content = output.getvalue()
        
        from fastapi.responses import Response
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=jamaica_care_requests_{datetime.utcnow().strftime('%Y%m%d')}.csv"}
        )

# ============== MULTI-LANGUAGE SUPPORT ==============

# Translations dictionary
TRANSLATIONS = {
    "en": {
        "welcome": "Welcome to Jamaica Care",
        "help_needed": "Help Needed",
        "volunteer": "Volunteer",
        "user": "User",
        "create_request": "Create Request",
        "my_requests": "My Requests",
        "my_offers": "My Offers",
        "profile": "Profile",
        "settings": "Settings",
        "logout": "Logout",
        "login": "Login",
        "register": "Register",
        "email": "Email",
        "password": "Password",
        "name": "Name",
        "submit": "Submit",
        "cancel": "Cancel",
        "save": "Save",
        "delete": "Delete",
        "edit": "Edit",
        "view": "View",
        "search": "Search",
        "filter": "Filter",
        "status_pending": "Pending",
        "status_accepted": "Accepted",
        "status_completed": "Completed",
        "status_cancelled": "Cancelled"
    },
    "jm": {
        "welcome": "Welcome to Jamaica Care",
        "help_needed": "Help Need",
        "volunteer": "Voluntia",
        "user": "Yooza",
        "create_request": "Mek Request",
        "my_requests": "Mi Requests",
        "my_offers": "Mi Offers",
        "profile": "Profile",
        "settings": "Settings",
        "logout": "Log Out",
        "login": "Log Een",
        "register": "Sign Up",
        "email": "Email",
        "password": "Password",
        "name": "Name",
        "submit": "Sen Eet",
        "cancel": "Cancel",
        "save": "Save",
        "delete": "Delete",
        "edit": "Change",
        "view": "Look",
        "search": "Search",
        "filter": "Filter",
        "status_pending": "A Wait",
        "status_accepted": "Tek Up",
        "status_completed": "Done",
        "status_cancelled": "Cancel"
    }
}

@app.get("/api/translations/{lang}")
async def get_translations(lang: str):
    """Get translations for a specific language"""
    if lang not in TRANSLATIONS:
        lang = "en"
    return {"language": lang, "translations": TRANSLATIONS[lang]}

@app.put("/api/user/language")
async def update_language_preference(
    language: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user's preferred language"""
    if language not in ["en", "jm"]:
        raise HTTPException(status_code=400, detail="Invalid language. Use 'en' or 'jm'")
    
    current_user.preferred_language = language
    await db.commit()
    
    return {"success": True, "language": language}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
