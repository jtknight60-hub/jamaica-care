"""
Push Notification Triggers Service
Sends push notifications for key volunteer events
"""
import os
import json
import logging
from datetime import datetime
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import User, PushSubscription, Notification

logger = logging.getLogger(__name__)

# VAPID configuration
VAPID_PRIVATE_KEY = os.environ.get('VAPID_PRIVATE_KEY', '')
VAPID_PUBLIC_KEY = os.environ.get('VAPID_PUBLIC_KEY', '')
VAPID_CLAIMS_EMAIL = os.environ.get('VAPID_CLAIMS_EMAIL', 'admin@jamaica-care.com')


async def send_push_to_user(
    user_id: str,
    title: str,
    body: str,
    icon: str = "/assets/jamaica-heart.svg",
    badge: str = "/assets/badge-72.png",
    url: str = "/",
    data: dict = None,
    db: AsyncSession = None
) -> bool:
    """
    Send a push notification to a specific user's subscribed devices.
    Returns True if at least one notification was sent successfully.
    """
    if not VAPID_PRIVATE_KEY:
        logger.warning("VAPID_PRIVATE_KEY not configured, skipping push notification")
        return False
    
    try:
        from pywebpush import webpush, WebPushException
        
        # Get user's active push subscriptions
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
        
        # Build notification payload
        payload = json.dumps({
            "title": title,
            "body": body,
            "icon": icon,
            "badge": badge,
            "data": {
                "url": url,
                **(data or {})
            },
            "timestamp": datetime.utcnow().isoformat(),
            "requireInteraction": True
        })
        
        sent_count = 0
        failed_endpoints = []
        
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
                    vapid_claims={"sub": f"mailto:{VAPID_CLAIMS_EMAIL}"}
                )
                sent_count += 1
                logger.info(f"Push sent to user {user_id} via endpoint {sub.endpoint[:50]}...")
                
            except WebPushException as e:
                logger.error(f"Push failed for subscription {sub.id}: {e}")
                # Mark invalid subscriptions as inactive
                if e.response and e.response.status_code in [404, 410]:
                    sub.is_active = False
                    failed_endpoints.append(sub.id)
        
        if failed_endpoints:
            await db.commit()
            logger.info(f"Marked {len(failed_endpoints)} invalid subscriptions as inactive")
        
        logger.info(f"Sent {sent_count}/{len(subscriptions)} push notifications to user {user_id}")
        return sent_count > 0
        
    except Exception as e:
        logger.error(f"Failed to send push notification: {str(e)}")
        return False


async def send_push_to_multiple_users(
    user_ids: List[str],
    title: str,
    body: str,
    url: str = "/",
    data: dict = None,
    db: AsyncSession = None
) -> dict:
    """Send push notification to multiple users"""
    results = {"sent": 0, "failed": 0, "no_subscription": 0}
    
    for user_id in user_ids:
        success = await send_push_to_user(
            user_id=user_id,
            title=title,
            body=body,
            url=url,
            data=data,
            db=db
        )
        if success:
            results["sent"] += 1
        else:
            results["failed"] += 1
    
    return results


# ============== EVENT TRIGGER FUNCTIONS ==============

async def notify_new_help_request_in_area(
    request_id: str,
    parish: str,
    request_type: str,
    urgency: str,
    db: AsyncSession
) -> dict:
    """
    Notify volunteers in the same parish about a new help request.
    Called when a new help request is created.
    """
    # Get volunteers in the same parish who have push enabled
    result = await db.execute(
        select(User).where(
            User.role == 'volunteer',
            User.parish == parish,
            User.notify_push == True
        )
    )
    volunteers = result.scalars().all()
    
    if not volunteers:
        logger.info(f"No volunteers with push enabled in {parish}")
        return {"sent": 0, "total_volunteers": 0}
    
    # Customize message based on urgency
    if urgency == 'emergency':
        title = "🚨 URGENT Help Request Nearby!"
        body = f"Emergency {request_type} request in {parish}. Someone needs immediate assistance!"
    elif urgency == 'high':
        title = "⚡ New High-Priority Request"
        body = f"A {request_type} request needs attention in {parish}."
    else:
        title = "🤝 New Help Request in Your Area"
        body = f"Someone in {parish} needs help with {request_type}."
    
    sent_count = 0
    for volunteer in volunteers:
        success = await send_push_to_user(
            user_id=volunteer.id,
            title=title,
            body=body,
            url=f"/requests/{request_id}",
            data={
                "type": "new_request",
                "request_id": request_id,
                "parish": parish,
                "urgency": urgency
            },
            db=db
        )
        if success:
            sent_count += 1
    
    logger.info(f"Notified {sent_count}/{len(volunteers)} volunteers about new request in {parish}")
    return {"sent": sent_count, "total_volunteers": len(volunteers)}


async def notify_offer_accepted(
    volunteer_id: str,
    request_id: str,
    requester_name: str,
    request_type: str,
    db: AsyncSession
) -> bool:
    """
    Notify a volunteer that their offer to help was accepted.
    Called when a requester accepts a volunteer's offer.
    """
    return await send_push_to_user(
        user_id=volunteer_id,
        title="✅ Your Offer Was Accepted!",
        body=f"{requester_name} accepted your offer to help with {request_type}. Check the details!",
        url=f"/my-offers/{request_id}",
        data={
            "type": "offer_accepted",
            "request_id": request_id
        },
        db=db
    )


async def notify_offer_completed(
    volunteer_id: str,
    request_type: str,
    points_earned: int,
    db: AsyncSession
) -> bool:
    """
    Notify a volunteer that a task was marked as completed.
    Called when a request is completed successfully.
    """
    return await send_push_to_user(
        user_id=volunteer_id,
        title="🎉 Task Completed - Great Job!",
        body=f"You've completed a {request_type} task and earned {points_earned} points! Keep making a difference!",
        url="/my-impact",
        data={
            "type": "task_completed",
            "points_earned": points_earned
        },
        db=db
    )


async def notify_milestone_achieved(
    volunteer_id: str,
    milestone_name: str,
    milestone_icon: str,
    db: AsyncSession
) -> bool:
    """
    Notify a volunteer that they've achieved a new milestone.
    Called when a volunteer reaches a new badge/milestone.
    """
    return await send_push_to_user(
        user_id=volunteer_id,
        title=f"🏆 New Badge Earned: {milestone_name}!",
        body=f"Congratulations! You've earned the {milestone_icon} {milestone_name} badge. Share your achievement!",
        url="/my-impact",
        data={
            "type": "milestone_achieved",
            "milestone_name": milestone_name
        },
        db=db
    )


async def notify_weekly_progress(
    volunteer_id: str,
    tasks_completed: int,
    points_earned: int,
    rank: int,
    db: AsyncSession
) -> bool:
    """
    Send weekly progress update to a volunteer.
    Called by the weekly reports scheduler.
    """
    if tasks_completed > 0:
        title = f"📊 Your Weekly Impact: {tasks_completed} Tasks!"
        body = f"You helped {tasks_completed} people this week and earned {points_earned} points. You're ranked #{rank}!"
    else:
        title = "📊 Weekly Update - Time to Help!"
        body = "No tasks this week? Check out help requests in your area and make an impact!"
    
    return await send_push_to_user(
        user_id=volunteer_id,
        title=title,
        body=body,
        url="/my-impact",
        data={
            "type": "weekly_progress",
            "tasks_completed": tasks_completed,
            "points_earned": points_earned,
            "rank": rank
        },
        db=db
    )


async def notify_new_message(
    recipient_id: str,
    sender_name: str,
    message_preview: str,
    conversation_id: str,
    db: AsyncSession
) -> bool:
    """
    Notify a user about a new message.
    Called when a new message is sent in a conversation.
    """
    # Truncate message preview
    preview = message_preview[:50] + "..." if len(message_preview) > 50 else message_preview
    
    return await send_push_to_user(
        user_id=recipient_id,
        title=f"💬 New Message from {sender_name}",
        body=preview,
        url=f"/messages/{conversation_id}",
        data={
            "type": "new_message",
            "conversation_id": conversation_id,
            "sender_name": sender_name
        },
        db=db
    )


async def notify_sos_alert(
    responder_ids: List[str],
    sos_location: str,
    sos_type: str,
    sos_id: str,
    db: AsyncSession
) -> dict:
    """
    Send urgent SOS alert to nearby responders.
    Called when an SOS emergency is triggered.
    """
    return await send_push_to_multiple_users(
        user_ids=responder_ids,
        title="🆘 EMERGENCY SOS ALERT!",
        body=f"Emergency {sos_type} reported near {sos_location}. Immediate assistance needed!",
        url=f"/sos/{sos_id}",
        data={
            "type": "sos_alert",
            "sos_id": sos_id,
            "priority": "critical"
        },
        db=db
    )


# ============== DATABASE NOTIFICATION CREATION ==============

async def create_db_notification(
    user_id: str,
    notification_type: str,
    title: str,
    message: str,
    data: dict = None,
    db: AsyncSession = None
) -> Optional[str]:
    """
    Create a notification record in the database.
    This is separate from push notifications - for in-app notification center.
    """
    try:
        import uuid
        notification = Notification(
            id=str(uuid.uuid4()),
            user_id=user_id,
            type=notification_type,
            title=title,
            message=message,
            data=json.dumps(data) if data else None,
            read=False
        )
        db.add(notification)
        await db.commit()
        return notification.id
    except Exception as e:
        logger.error(f"Failed to create notification: {str(e)}")
        return None
