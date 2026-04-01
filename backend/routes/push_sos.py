"""
Push Notification and SOS routes
"""
import os
import json
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy import select, and_, delete
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, Request as HelpRequest, Notification, PushSubscription
from utils import get_current_user

router = APIRouter(prefix="/api", tags=["Push & SOS"])
logger = logging.getLogger(__name__)

# VAPID keys for Web Push (loaded from environment)
VAPID_PRIVATE_KEY = os.environ.get('VAPID_PRIVATE_KEY', '')
VAPID_PUBLIC_KEY = os.environ.get('VAPID_PUBLIC_KEY', 'BGroWzjXrwIiH6pX5lmrdJ9hXfvUOb1iZsiAV69ZqstxuRHd_PJf_oZMFAYztONwvWTcrrCVTCKkFk6N-0dyTns')
VAPID_CLAIMS_EMAIL = os.environ.get('VAPID_CLAIMS_EMAIL', 'admin@jamaica-care.com')
VAPID_CLAIMS = {"sub": f"mailto:{VAPID_CLAIMS_EMAIL}"}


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


async def send_push_notification(user_id: str, title: str, body: str, data: dict = None, db: AsyncSession = None):
    """Send push notification to a user's subscribed devices"""
    if not VAPID_PRIVATE_KEY:
        logger.warning("VAPID_PRIVATE_KEY not configured, skipping push notification")
        return False
    
    try:
        from pywebpush import webpush, WebPushException
        
        # Get user's push subscriptions from database
        result = await db.execute(
            select(PushSubscription).where(
                PushSubscription.user_id == user_id,
                PushSubscription.is_active == True
            )
        )
        subscriptions = result.scalars().all()
        
        if not subscriptions:
            logger.info(f"No push subscriptions found for user {user_id}")
            return False
        
        payload = json.dumps({
            "title": title,
            "body": body,
            "icon": "/assets/jamaica-heart.svg",
            "badge": "/assets/badge-72.png",
            "data": data or {},
            "timestamp": datetime.utcnow().isoformat()
        })
        
        sent_count = 0
        for sub in subscriptions:
            try:
                subscription_info = {
                    "endpoint": sub.endpoint,
                    "keys": {
                        "p256dh": sub.p256dh_key,
                        "auth": sub.auth_key
                    }
                }
                
                webpush(
                    subscription_info=subscription_info,
                    data=payload,
                    vapid_private_key=VAPID_PRIVATE_KEY,
                    vapid_claims=VAPID_CLAIMS
                )
                sent_count += 1
            except WebPushException as e:
                logger.error(f"Push notification failed for subscription {sub.id}: {e}")
                # If subscription is invalid, mark as inactive
                if e.response and e.response.status_code in [404, 410]:
                    sub.is_active = False
                    await db.commit()
        
        logger.info(f"Sent {sent_count} push notifications to user {user_id}")
        return sent_count > 0
        
    except Exception as e:
        logger.error(f"Failed to send push notification: {str(e)}")
        return False


@router.get("/push/vapid-public-key")
async def get_vapid_public_key():
    """Get the VAPID public key for push subscription"""
    return {"publicKey": VAPID_PUBLIC_KEY}


@router.post("/push/subscribe")
async def subscribe_push(
    data: PushSubscribeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Subscribe to push notifications - stores subscription in database"""
    subscription = data.subscription
    endpoint = subscription.get('endpoint')
    keys = subscription.get('keys', {})
    
    if not endpoint or not keys.get('p256dh') or not keys.get('auth'):
        raise HTTPException(status_code=400, detail="Invalid subscription data")
    
    # Check if already subscribed with this endpoint
    existing = await db.execute(
        select(PushSubscription).where(
            PushSubscription.user_id == current_user.id,
            PushSubscription.endpoint == endpoint
        )
    )
    existing_sub = existing.scalar_one_or_none()
    
    if existing_sub:
        # Update existing subscription
        existing_sub.p256dh_key = keys['p256dh']
        existing_sub.auth_key = keys['auth']
        existing_sub.is_active = True
        existing_sub.updated_at = datetime.utcnow()
    else:
        # Create new subscription
        new_sub = PushSubscription(
            user_id=current_user.id,
            endpoint=endpoint,
            p256dh_key=keys['p256dh'],
            auth_key=keys['auth'],
            is_active=True
        )
        db.add(new_sub)
    
    # Update user's push notification preference
    current_user.notify_push = True
    
    await db.commit()
    
    logger.info(f"User {current_user.id} subscribed to push notifications")
    
    return {"success": True, "message": "Subscribed to push notifications"}


@router.post("/push/unsubscribe")
async def unsubscribe_push(
    data: PushUnsubscribeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Unsubscribe from push notifications"""
    # Mark subscription as inactive (don't delete for audit)
    result = await db.execute(
        select(PushSubscription).where(
            PushSubscription.user_id == current_user.id,
            PushSubscription.endpoint == data.endpoint
        )
    )
    sub = result.scalar_one_or_none()
    
    if sub:
        sub.is_active = False
        await db.commit()
    
    return {"success": True, "message": "Unsubscribed from push notifications"}


@router.get("/push/status")
async def push_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Check push notification subscription status"""
    result = await db.execute(
        select(PushSubscription).where(
            PushSubscription.user_id == current_user.id,
            PushSubscription.is_active == True
        )
    )
    subscriptions = result.scalars().all()
    
    return {
        "subscribed": len(subscriptions) > 0,
        "subscription_count": len(subscriptions),
        "notify_push_enabled": current_user.notify_push if hasattr(current_user, 'notify_push') else False
    }


@router.post("/push/test")
async def test_push_notification(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a test push notification to the current user"""
    success = await send_push_notification(
        user_id=current_user.id,
        title="Test Notification",
        body="This is a test push notification from Jamaica Care!",
        data={"type": "test", "url": "/notifications"},
        db=db
    )
    
    return {
        "success": success,
        "message": "Test notification sent" if success else "Failed to send test notification"
    }


class BroadcastNotificationRequest(BaseModel):
    title: str
    body: str
    url: Optional[str] = "/"
    target_parish: Optional[str] = None  # None = all volunteers
    target_role: Optional[str] = "volunteer"  # volunteer, requester, all


@router.post("/push/broadcast")
async def broadcast_push_notification(
    data: BroadcastNotificationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a push notification to multiple users (admin only).
    Can target by parish and/or role.
    """
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Build query for target users
    query = select(User).where(User.notify_push == True)
    
    if data.target_parish:
        query = query.where(User.parish == data.target_parish)
    
    if data.target_role and data.target_role != 'all':
        query = query.where(User.role == data.target_role)
    
    result = await db.execute(query)
    target_users = result.scalars().all()
    
    if not target_users:
        return {"success": False, "message": "No users found matching criteria", "sent": 0, "total": 0}
    
    sent_count = 0
    for user in target_users:
        success = await send_push_notification(
            user_id=user.id,
            title=data.title,
            body=data.body,
            data={"type": "broadcast", "url": data.url},
            db=db
        )
        if success:
            sent_count += 1
    
    return {
        "success": sent_count > 0,
        "message": f"Broadcast sent to {sent_count} users",
        "sent": sent_count,
        "total": len(target_users)
    }


@router.get("/push/debug-config")
async def debug_push_config():
    """Check VAPID key configuration (non-sensitive info only)"""
    return {
        "vapid_public_key_set": bool(VAPID_PUBLIC_KEY),
        "vapid_private_key_set": bool(VAPID_PRIVATE_KEY),
        "vapid_public_key_preview": VAPID_PUBLIC_KEY[:20] + "..." if VAPID_PUBLIC_KEY else None,
        "claims_email": VAPID_CLAIMS_EMAIL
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
