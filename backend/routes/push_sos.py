"""
Push Notification and SOS routes
"""
import os
import json
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, Request as HelpRequest, Notification
from utils import get_current_user

router = APIRouter(prefix="/api", tags=["Push & SOS"])
logger = logging.getLogger(__name__)


# ============== PUSH NOTIFICATION MODELS ==============
class PushSubscriptionKeys(BaseModel):
    p256dh: str
    auth: str


class PushSubscriptionData(BaseModel):
    endpoint: str
    keys: PushSubscriptionKeys
    expirationTime: Optional[str] = None


class PushSubscribeRequest(BaseModel):
    subscription: dict


class PushUnsubscribeRequest(BaseModel):
    endpoint: str


# Store subscriptions in memory (in production, use database)
# Format: {user_id: [subscription_data]}
push_subscriptions: dict = {}


@router.post("/push/subscribe")
async def subscribe_push(
    data: PushSubscribeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Subscribe to push notifications"""
    user_id = current_user.id
    subscription = data.subscription
    
    if user_id not in push_subscriptions:
        push_subscriptions[user_id] = []
    
    # Check if already subscribed
    existing = [s for s in push_subscriptions[user_id] if s.get('endpoint') == subscription.get('endpoint')]
    if not existing:
        push_subscriptions[user_id].append(subscription)
    
    logger.info(f"User {user_id} subscribed to push notifications")
    
    return {"success": True, "message": "Subscribed to push notifications"}


@router.post("/push/unsubscribe")
async def unsubscribe_push(
    data: PushUnsubscribeRequest,
    current_user: User = Depends(get_current_user)
):
    """Unsubscribe from push notifications"""
    user_id = current_user.id
    
    if user_id in push_subscriptions:
        push_subscriptions[user_id] = [
            s for s in push_subscriptions[user_id] 
            if s.get('endpoint') != data.endpoint
        ]
    
    return {"success": True, "message": "Unsubscribed from push notifications"}


@router.get("/push/status")
async def push_status(current_user: User = Depends(get_current_user)):
    """Check push notification subscription status"""
    user_id = current_user.id
    subscribed = user_id in push_subscriptions and len(push_subscriptions[user_id]) > 0
    
    return {
        "subscribed": subscribed,
        "subscription_count": len(push_subscriptions.get(user_id, []))
    }


# ============== EMERGENCY SOS ==============
class SOSRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    parish: Optional[str] = None
    message: Optional[str] = None


@router.post("/sos")
async def create_sos_request(
    data: SOSRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create an emergency SOS request - highest priority, instant notification"""
    
    # Create emergency request
    sos_request = HelpRequest(
        title="🚨 EMERGENCY SOS",
        description=data.message or f"Emergency help needed! User {current_user.name} requires immediate assistance.",
        status="pending",
        urgency="critical",
        category="medical",  # Default to medical for emergencies
        parish=data.parish or current_user.parish,
        latitude=data.latitude,
        longitude=data.longitude,
        user_id=current_user.id,
        is_featured=True  # Auto-feature emergency requests
    )
    
    db.add(sos_request)
    await db.commit()
    await db.refresh(sos_request)
    
    # Find nearby volunteers (same parish or all if no parish)
    parish_filter = data.parish or current_user.parish
    
    if parish_filter:
        volunteers_result = await db.execute(
            select(User).where(
                and_(
                    User.role == 'volunteer',
                    User.is_active == True,
                    User.parish == parish_filter
                )
            )
        )
    else:
        volunteers_result = await db.execute(
            select(User).where(
                and_(
                    User.role == 'volunteer',
                    User.is_active == True
                )
            ).limit(50)  # Limit to prevent spam
        )
    
    volunteers = volunteers_result.scalars().all()
    
    # Create notifications for all nearby volunteers
    notifications_created = 0
    for volunteer in volunteers:
        if volunteer.id != current_user.id:
            notification = Notification(
                user_id=volunteer.id,
                type="emergency_sos",
                title="🚨 EMERGENCY SOS ALERT",
                message=f"{current_user.name} needs immediate help in {parish_filter or 'your area'}!",
                data=json.dumps({
                    "request_id": sos_request.id,
                    "latitude": data.latitude,
                    "longitude": data.longitude,
                    "parish": parish_filter
                })
            )
            db.add(notification)
            notifications_created += 1
    
    await db.commit()
    
    logger.info(f"SOS created by {current_user.id}, notified {notifications_created} volunteers")
    
    return {
        "success": True,
        "request_id": sos_request.id,
        "volunteers_notified": notifications_created,
        "message": f"Emergency alert sent to {notifications_created} volunteers in your area!"
    }


# ============== FEATURED REQUESTS ==============
class FeatureRequestData(BaseModel):
    request_id: str
    duration_hours: int = 24  # Default 24 hours


@router.post("/requests/{request_id}/feature")
async def feature_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a request as featured (premium visibility)"""
    
    # Get the request
    result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == request_id)
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Only owner can feature their request
    if help_request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Only the request owner can feature it")
    
    # Mark as featured
    help_request.is_featured = True
    await db.commit()
    
    return {
        "success": True,
        "message": "Request is now featured and will appear at the top of search results",
        "request_id": request_id,
        "is_featured": True
    }


@router.delete("/requests/{request_id}/feature")
async def unfeature_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove featured status from a request"""
    
    result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == request_id)
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if help_request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    help_request.is_featured = False
    await db.commit()
    
    return {"success": True, "is_featured": False}


@router.get("/requests/featured")
async def get_featured_requests(
    db: AsyncSession = Depends(get_db)
):
    """Get all featured requests (public endpoint)"""
    
    result = await db.execute(
        select(HelpRequest)
        .where(
            and_(
                HelpRequest.is_featured == True,
                HelpRequest.status == 'pending'
            )
        )
        .order_by(HelpRequest.created_at.desc())
        .limit(10)
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description[:200] + "..." if len(r.description) > 200 else r.description,
            "category": r.category,
            "urgency": r.urgency,
            "parish": r.parish,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in requests
    ]
