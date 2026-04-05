"""
Jamaica Care API - Main Server
Refactored: Routes split into separate modules for maintainability
"""
import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

load_dotenv(Path(__file__).parent / '.env')

from database import engine
from models import Base
from models_corporate import Company, CompanyMember, CompanyInvite, TeamEvent, TeamEventParticipant, CorporatePlan
from security import add_security_headers, SECURITY_HEADERS

# Import all routers
from routes import (
    auth_router,
    users_router,
    requests_router,
    offers_router,
    messages_router,
    volunteers_router,
    reviews_router,
    admin_router,
    misc_router,
    chat_router,
    notifications_router,
    payments_router,
    push_sos_router,
    reports_router,
    referrals_router,
    premium_router
)
from routes.community import router as community_router
from routes.corporate import router as corporate_router
from routes.admin_premium import router as admin_premium_router
from routes.advanced_analytics import router as advanced_analytics_router
from routes.volunteer_matching import router as volunteer_matching_router
from routes.impact_dashboard import router as impact_dashboard_router
from routes.scheduler import router as scheduler_router
from routes.ai_agents import router as ai_agents_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('jamaica_care')


# ============== APP LIFECYCLE ==============
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle - startup and shutdown"""
    # Startup
    logger.info("Starting Jamaica Care API...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Jamaica Care API...")


# ============== CREATE APP ==============
app = FastAPI(
    title="Jamaica Care API",
    description="Platform connecting people with disabilities to volunteers across Jamaica",
    version="2.0.0",
    lifespan=lifespan
)


# ============== MIDDLEWARE ==============
@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    for header, value in SECURITY_HEADERS.items():
        response.headers[header] = value
    return response


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== STATIC FILES ==============
UPLOAD_DIR = Path("/app/backend/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
(UPLOAD_DIR / "avatars").mkdir(exist_ok=True)

app.mount("/api/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ============== REGISTER ROUTERS ==============
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(requests_router)
app.include_router(offers_router)
app.include_router(messages_router)
app.include_router(impact_dashboard_router)  # Must come before volunteers_router to avoid route shadowing
app.include_router(volunteers_router)
app.include_router(reviews_router)
app.include_router(admin_router)
app.include_router(misc_router)
app.include_router(chat_router)
app.include_router(notifications_router)
app.include_router(payments_router)
app.include_router(push_sos_router)
app.include_router(reports_router)
app.include_router(referrals_router)
app.include_router(premium_router)
app.include_router(community_router)
app.include_router(corporate_router)
app.include_router(admin_premium_router)
app.include_router(advanced_analytics_router)
app.include_router(volunteer_matching_router)
app.include_router(scheduler_router)
app.include_router(ai_agents_router)

# Square Payment Gateway
from routes.square_payments import router as square_router
app.include_router(square_router)


# ============== ALIAS ROUTES (for frontend compatibility) ==============
# Frontend calls /api/volunteers/{id}/stats but route is /api/volunteer/{id}/stats
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models import User, VolunteerStats
from sqlalchemy import select

alias_router = APIRouter(prefix="/api/volunteers", tags=["Volunteers Alias"])

@alias_router.get("/{user_id}/stats")
async def get_volunteer_stats_alias(user_id: str, db: AsyncSession = Depends(get_db)):
    """Alias for /api/volunteer/{user_id}/stats - frontend compatibility"""
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user:
        return {"user_id": user_id, "points": 0, "level": 1, "badges": [], "requests_completed": 0, "people_helped": 0}
    
    stats_result = await db.execute(select(VolunteerStats).where(VolunteerStats.user_id == user_id))
    stats = stats_result.scalar_one_or_none()
    
    if not stats:
        return {
            "user_id": user_id,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "points": 0,
            "level": 1,
            "badges": [],
            "requests_completed": 0,
            "people_helped": 0
        }
    
    return {
        "user_id": user_id,
        "name": user.name,
        "avatar_url": user.avatar_url,
        "points": stats.points,
        "level": stats.level,
        "badges": stats.badges or [],
        "requests_completed": stats.requests_completed,
        "people_helped": stats.people_helped
    }

app.include_router(alias_router)


# ============== MAP DATA ENDPOINT ==============
from datetime import datetime, timedelta
from models import User, Request as HelpRequest, VolunteerLocation
from sqlalchemy.orm import selectinload

@app.get("/api/map/data")
async def get_map_data(db: AsyncSession = Depends(get_db)):
    """Get real-time map data for users and requests - public endpoint for map display"""
    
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
        logger.error(f"Error fetching volunteer locations: {e}")
        active_locations = []
    
    return {
        "users": [
            {
                "id": u.id,
                "name": u.name,
                "role": u.role,
                "parish": u.parish,
                "latitude": getattr(u, 'latitude', None),
                "longitude": getattr(u, 'longitude', None),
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
                "latitude": getattr(r, 'latitude', None),
                "longitude": getattr(r, 'longitude', None),
                "user_name": r.user.name if r.user else "Unknown",
                "is_featured": getattr(r, 'is_featured', False)
            }
            for r in requests
        ],
        "live_volunteers": [
            {
                "id": loc.user.id if loc.user else None,
                "name": loc.user.name if loc.user else "Unknown",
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


# ============== WEBSOCKET (kept in main for connection management) ==============
class ConnectionManager:
    """WebSocket connection manager for real-time features"""
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}
        self.admin_connections: list[WebSocket] = []  # Separate admin connections
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
    
    async def connect_admin(self, websocket: WebSocket):
        """Connect admin for real-time updates"""
        await websocket.accept()
        self.admin_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
    
    def disconnect_admin(self, websocket: WebSocket):
        if websocket in self.admin_connections:
            self.admin_connections.remove(websocket)
    
    async def send_to_user(self, user_id: str, message: dict):
        if user_id in self.active_connections:
            for ws in self.active_connections[user_id]:
                try:
                    await ws.send_json(message)
                except:
                    pass
    
    async def broadcast_to_admins(self, message: dict):
        """Broadcast message to all connected admins"""
        disconnected = []
        for ws in self.admin_connections:
            try:
                await ws.send_json(message)
            except:
                disconnected.append(ws)
        # Clean up disconnected
        for ws in disconnected:
            self.admin_connections.remove(ws)

manager = ConnectionManager()

# Make manager accessible to routes for broadcasting
app.state.ws_manager = manager


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for real-time notifications"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for ping/pong
            await websocket.send_text(f"received: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)


@app.websocket("/api/ws/notifications/{user_id}")
async def notifications_websocket_endpoint(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for frontend notifications (via /api prefix)"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong for keep-alive
            if data == "ping":
                await websocket.send_text("pong")
            else:
                await websocket.send_text(f"received: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)


@app.websocket("/ws/admin/live")
async def admin_websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for admin real-time updates"""
    await manager.connect_admin(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect_admin(websocket)


# ============== ROOT ENDPOINT ==============
@app.get("/")
async def root():
    return {
        "name": "Jamaica Care API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/api")
async def api_root():
    return {
        "message": "Welcome to Jamaica Care API",
        "version": "2.0.0",
        "endpoints": {
            "auth": "/api/auth",
            "users": "/api/users",
            "requests": "/api/requests",
            "offers": "/api/offers",
            "messages": "/api/messages",
            "volunteers": "/api/volunteer",
            "reviews": "/api/reviews",
            "admin": "/api/admin"
        }
    }


# ============== RUN SERVER ==============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
