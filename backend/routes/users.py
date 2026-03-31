"""
User routes - profile, settings, avatar, notifications
"""
import os
import shutil
import base64
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User
from schemas import ProfileUpdate, UpdateRoleRequest, NotificationPreferencesData
from utils import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])

UPLOAD_DIR = Path("/app/backend/uploads/avatars")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get current user's profile"""
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "phone": current_user.phone,
        "role": current_user.role,
        "parish": current_user.parish,
        "avatar_url": current_user.avatar_url,
        "is_verified": current_user.is_verified,
        "email_verified": getattr(current_user, 'email_verified', False),
        "preferred_language": getattr(current_user, 'preferred_language', 'en'),
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }


@router.put("/profile")
async def update_profile(data: ProfileUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Update current user's profile"""
    if data.name:
        current_user.name = data.name
    if data.phone is not None:
        current_user.phone = data.phone
    if data.parish is not None:
        current_user.parish = data.parish
    if data.avatar_url is not None:
        current_user.avatar_url = data.avatar_url
    
    await db.commit()
    await db.refresh(current_user)
    
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "phone": current_user.phone,
        "role": current_user.role,
        "parish": current_user.parish,
        "avatar_url": current_user.avatar_url,
        "is_verified": current_user.is_verified
    }


@router.put("/location")
async def update_location(latitude: float, longitude: float, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Update user's location"""
    current_user.latitude = latitude
    current_user.longitude = longitude
    await db.commit()
    return {"success": True}


@router.put("/{user_id}/role")
async def update_user_role(
    user_id: str,
    data: UpdateRoleRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a user's role (for social login role selection)"""
    # Allow users to update their own role, or admins to update anyone
    if current_user.id != user_id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized to update this user's role")
    
    # Validate role
    if data.role not in ['user', 'volunteer']:
        raise HTTPException(status_code=400, detail="Invalid role. Must be 'user' or 'volunteer'")
    
    # Get the target user
    result = await db.execute(select(User).where(User.id == user_id))
    target_user = result.scalar_one_or_none()
    
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update role
    target_user.role = data.role
    await db.commit()
    await db.refresh(target_user)
    
    return {
        "success": True,
        "user": {
            "id": target_user.id,
            "name": target_user.name,
            "email": target_user.email,
            "role": target_user.role
        }
    }


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Upload user avatar"""
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: JPEG, PNG, GIF, WebP")
    
    # Generate filename
    ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{current_user.id}.{ext}"
    filepath = UPLOAD_DIR / filename
    
    # Save file
    with open(filepath, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Update user avatar URL
    avatar_url = f"/api/uploads/avatars/{filename}"
    current_user.avatar_url = avatar_url
    await db.commit()
    
    return {"avatar_url": avatar_url}


@router.delete("/avatar")
async def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete user avatar"""
    if current_user.avatar_url and current_user.avatar_url.startswith('/api/uploads/'):
        # Try to delete the file
        filename = current_user.avatar_url.split('/')[-1]
        filepath = UPLOAD_DIR / filename
        if filepath.exists():
            filepath.unlink()
    
    current_user.avatar_url = None
    await db.commit()
    
    return {"success": True}


@router.get("/notification-preferences")
async def get_notification_preferences(current_user: User = Depends(get_current_user)):
    """Get user's notification preferences from database"""
    return {
        "emailEnabled": current_user.email_notifications if current_user.email_notifications is not None else True,
        "pushEnabled": current_user.push_notifications if current_user.push_notifications is not None else True,
        "smsEnabled": current_user.sms_notifications if current_user.sms_notifications is not None else False,
        "newRequests": current_user.notify_new_requests if current_user.notify_new_requests is not None else True,
        "volunteerResponses": current_user.notify_volunteer_responses if current_user.notify_volunteer_responses is not None else True,
        "messages": current_user.notify_messages if current_user.notify_messages is not None else True,
        "weeklySummary": current_user.notify_weekly_summary if current_user.notify_weekly_summary is not None else False
    }


@router.put("/notification-preferences")
async def update_notification_preferences(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user's notification preferences - saves to database"""
    # Update user preferences
    if 'emailEnabled' in data:
        current_user.email_notifications = data['emailEnabled']
    if 'pushEnabled' in data:
        current_user.push_notifications = data['pushEnabled']
    if 'smsEnabled' in data:
        current_user.sms_notifications = data['smsEnabled']
    if 'newRequests' in data:
        current_user.notify_new_requests = data['newRequests']
    if 'volunteerResponses' in data:
        current_user.notify_volunteer_responses = data['volunteerResponses']
    if 'messages' in data:
        current_user.notify_messages = data['messages']
    if 'weeklySummary' in data:
        current_user.notify_weekly_summary = data['weeklySummary']
    
    await db.commit()
    
    return {
        "success": True,
        "preferences": {
            "emailEnabled": current_user.email_notifications,
            "pushEnabled": current_user.push_notifications,
            "smsEnabled": current_user.sms_notifications,
            "newRequests": current_user.notify_new_requests,
            "volunteerResponses": current_user.notify_volunteer_responses,
            "messages": current_user.notify_messages,
            "weeklySummary": current_user.notify_weekly_summary
        }
    }


@router.put("/language")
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
