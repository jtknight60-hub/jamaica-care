"""
Authentication routes - login, register, OAuth, password reset, email verification
"""
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')
import uuid
import bcrypt
import httpx
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Request, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Subscription, EmailVerification
from schemas import (
    UserRegister, UserLogin, TokenResponse, UserResponse,
    ForgotPasswordRequest, ResetPasswordRequest, ChangePasswordRequest,
    GoogleCallbackRequest, FacebookCallbackRequest
)
from utils import create_token, verify_token, get_current_user
from email_service import send_welcome_email, send_password_reset_email, send_email_verification
from security import (
    check_rate_limit, get_client_ip, sanitize_input, validate_email,
    validate_password_strength, brute_force_protection, log_security_event
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# OAuth configuration
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')
FACEBOOK_APP_ID = os.environ.get('FACEBOOK_APP_ID')
FACEBOOK_APP_SECRET = os.environ.get('FACEBOOK_APP_SECRET')


async def check_user_premium(user_id: str, db: AsyncSession) -> bool:
    """Check if user has an active premium subscription"""
    result = await db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.status == 'active'
        )
    )
    return result.scalar_one_or_none() is not None


@router.post("/register", response_model=TokenResponse)
async def register(data: UserRegister, request: Request, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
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
        role=data.role if data.role in ['user', 'volunteer'] else 'user',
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


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, request: Request, db: AsyncSession = Depends(get_db)):
    """Login with email and password"""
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
            user.locked_until = datetime.utcnow() + timedelta(minutes=30)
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
            phone=user.phone,
            parish=user.parish,
            avatar_url=user.avatar_url,
            is_verified=user.is_verified,
            is_premium=is_premium
        )
    )


@router.get("/verify")
async def verify_auth(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Verify the current authentication token"""
    is_premium = await check_user_premium(current_user.id, db)
    
    return {
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role,
            "is_active": current_user.is_active,
            "phone": current_user.phone,
            "parish": current_user.parish,
            "avatar_url": current_user.avatar_url,
            "is_verified": current_user.is_verified,
            "is_premium": is_premium
        }
    }


@router.post("/refresh")
async def refresh_token(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Refresh the authentication token - returns a new token with extended expiry"""
    is_premium = await check_user_premium(current_user.id, db)
    
    # Create new token
    new_token = create_token(current_user.id, current_user.role)
    
    return {
        "token": new_token,
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role,
            "is_active": current_user.is_active,
            "phone": current_user.phone,
            "parish": current_user.parish,
            "avatar_url": current_user.avatar_url,
            "is_verified": current_user.is_verified,
            "is_premium": is_premium
        }
    }


@router.post("/forgotpassword")
async def forgot_password(data: ForgotPasswordRequest, request: Request, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """Send password reset email"""
    await check_rate_limit(request, 'auth')
    
    data.email = data.email.lower().strip()
    
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    
    if not user:
        # Don't reveal if email exists for security
        return {"message": "If the email exists, a reset link will be sent"}
    
    reset_token = str(uuid.uuid4())
    user.reset_token = reset_token
    await db.commit()
    
    frontend_url = request.headers.get('origin', 'https://jamaica-care.com')
    background_tasks.add_task(send_password_reset_email, user.email, user.name, reset_token, frontend_url)
    
    return {"message": "If the email exists, a reset link will be sent"}


@router.post("/resetpassword/{token}")
async def reset_password(token: str, data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password using token"""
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


@router.post("/change-password")
async def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Change password for logged-in user"""
    if not current_user.password:
        raise HTTPException(status_code=400, detail="Cannot change password for social login accounts")
    
    if not bcrypt.checkpw(data.current_password.encode(), current_user.password.encode()):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    hashed = bcrypt.hashpw(data.new_password.encode(), bcrypt.gensalt()).decode()
    current_user.password = hashed
    await db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/google/callback")
async def google_callback(data: GoogleCallbackRequest, db: AsyncSession = Depends(get_db)):
    """Handle Google OAuth callback"""
    try:
        # Exchange code for tokens
        async with httpx.AsyncClient() as client:
            token_response = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": data.code,
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uri": data.redirect_uri,
                    "grant_type": "authorization_code"
                }
            )
            
            if token_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to exchange code for tokens")
            
            tokens = token_response.json()
            access_token = tokens.get("access_token")
            
            # Get user info
            user_response = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if user_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to get user info")
            
            user_info = user_response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth error: {str(e)}")
    
    email = user_info.get("email", "").lower()
    name = user_info.get("name", "")
    picture = user_info.get("picture", "")
    google_id = user_info.get("id", "")
    
    # Check if user exists
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    is_new_user = False
    
    if not user:
        # Create new user
        user = User(
            name=name,
            email=email,
            provider="google",
            provider_id=google_id,
            avatar_url=picture,
            is_active=True,
            email_verified=True,
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        is_new_user = True
    else:
        # Update existing user's Google info if needed
        if not user.provider:
            user.provider = "google"
            user.provider_id = google_id
        if not user.avatar_url and picture:
            user.avatar_url = picture
        user.email_verified = True
        await db.commit()
    
    is_premium = await check_user_premium(user.id, db)
    token = create_token(user.id, user.role)
    
    return {
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "avatar_url": user.avatar_url,
            "is_verified": user.is_verified,
            "is_premium": is_premium
        },
        "is_new_user": is_new_user
    }


@router.post("/facebook/callback")
async def facebook_callback(data: FacebookCallbackRequest, db: AsyncSession = Depends(get_db)):
    """Handle Facebook OAuth callback"""
    try:
        async with httpx.AsyncClient() as client:
            # Exchange code for access token
            token_response = await client.get(
                "https://graph.facebook.com/v18.0/oauth/access_token",
                params={
                    "client_id": FACEBOOK_APP_ID,
                    "client_secret": FACEBOOK_APP_SECRET,
                    "redirect_uri": data.redirect_uri,
                    "code": data.code
                }
            )
            
            if token_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to exchange code for tokens")
            
            tokens = token_response.json()
            access_token = tokens.get("access_token")
            
            # Get user info
            user_response = await client.get(
                "https://graph.facebook.com/me",
                params={
                    "fields": "id,name,email,picture.type(large)",
                    "access_token": access_token
                }
            )
            
            if user_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to get user info")
            
            user_info = user_response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth error: {str(e)}")
    
    email = user_info.get("email", "").lower()
    name = user_info.get("name", "")
    picture = user_info.get("picture", {}).get("data", {}).get("url", "")
    facebook_id = user_info.get("id", "")
    
    if not email:
        raise HTTPException(status_code=400, detail="Email permission required")
    
    # Check if user exists
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    is_new_user = False
    
    if not user:
        user = User(
            name=name,
            email=email,
            provider="facebook",
            provider_id=facebook_id,
            avatar_url=picture,
            is_active=True,
            email_verified=True,
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        is_new_user = True
    else:
        if not user.provider:
            user.provider = "facebook"
            user.provider_id = facebook_id
        if not user.avatar_url and picture:
            user.avatar_url = picture
        user.email_verified = True
        await db.commit()
    
    is_premium = await check_user_premium(user.id, db)
    token = create_token(user.id, user.role)
    
    return {
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "avatar_url": user.avatar_url,
            "is_verified": user.is_verified,
            "is_premium": is_premium
        },
        "is_new_user": is_new_user
    }


@router.post("/resend-verification")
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


@router.get("/verify-email/{token}")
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
