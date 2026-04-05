"""
Volunteer routes - availability, background checks, location tracking, matching
"""
import math
import logging
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, VolunteerAvailability, BackgroundCheck, VolunteerLocation, VolunteerStats
from schemas import AvailabilitySlot, BackgroundCheckSubmit, LocationUpdate, LocationToggle
from utils import get_current_user, calculate_distance

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/volunteer", tags=["Volunteers"])


# ============== AVAILABILITY CALENDAR ==============

@router.get("/availability")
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


@router.post("/availability")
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


@router.get("/{volunteer_id}/availability")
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

@router.get("/background-check")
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


@router.post("/background-check")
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


# ============== LOCATION TRACKING ==============

@router.post("/location")
async def update_volunteer_location(
    data: LocationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update volunteer's current location"""
    if current_user.role not in ['volunteer', 'admin']:
        raise HTTPException(status_code=403, detail="Only volunteers can share location")
    
    # Get or create location record
    result = await db.execute(
        select(VolunteerLocation).where(VolunteerLocation.user_id == current_user.id).order_by(VolunteerLocation.created_at.desc()).limit(1)
    )
    location = result.scalar_one_or_none()
    
    if not location:
        location = VolunteerLocation(user_id=current_user.id)
        db.add(location)
    
    location.latitude = data.latitude
    location.longitude = data.longitude
    location.accuracy = data.accuracy
    location.last_updated = datetime.utcnow()
    
    await db.commit()
    
    return {"success": True}


@router.post("/location/toggle")
async def toggle_location_sharing(
    data: LocationToggle,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Toggle location sharing on/off"""
    if current_user.role not in ['volunteer', 'admin']:
        raise HTTPException(status_code=403, detail="Only volunteers can share location")
    
    result = await db.execute(
        select(VolunteerLocation).where(VolunteerLocation.user_id == current_user.id).order_by(VolunteerLocation.created_at.desc()).limit(1)
    )
    location = result.scalar_one_or_none()
    
    if not location:
        location = VolunteerLocation(user_id=current_user.id, latitude=0.0, longitude=0.0)
        db.add(location)
    
    location.is_active = data.is_sharing
    # Don't set latitude/longitude to None as DB has NOT NULL constraint
    
    await db.commit()
    
    return {"success": True, "is_sharing": location.is_active}


@router.get("/location/status")
async def get_location_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current location sharing status"""
    result = await db.execute(
        select(VolunteerLocation).where(VolunteerLocation.user_id == current_user.id).order_by(VolunteerLocation.created_at.desc()).limit(1)
    )
    location = result.scalar_one_or_none()
    
    if not location:
        return {
            "is_sharing": False,
            "latitude": None,
            "longitude": None,
            "last_updated": None
        }
    
    return {
        "is_sharing": location.is_active,
        "latitude": location.latitude,
        "longitude": location.longitude,
        "last_updated": location.last_updated.isoformat() if location.last_updated else None
    }


# ============== TRAINING ==============

@router.get("/training-status")
async def get_training_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer's training completion status"""
    # Check if user has completed training
    if current_user.training_completed:
        return {
            "status": "verified",
            "completed_at": current_user.training_completed_at.isoformat() if current_user.training_completed_at else None,
            "certificate_sent": current_user.certificate_sent
        }
    elif current_user.is_verified:
        return {
            "status": "verified",
            "completed_at": None,
            "certificate_sent": False
        }
    else:
        return {
            "status": "not_started",
            "completed_at": None,
            "certificate_sent": False
        }


@router.post("/complete-training")
async def complete_training(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Complete training and send certificate"""
    import uuid
    from certificate_service import generate_certificate_pdf, send_certificate_email
    
    score = data.get("score", 0)
    
    # Require 80% to pass
    if score < 80:
        raise HTTPException(status_code=400, detail="Score must be 80% or higher to pass")
    
    # Mark training as complete (use naive datetime for database compatibility)
    current_user.training_completed = True
    current_user.training_completed_at = datetime.utcnow()
    current_user.is_verified = True
    
    # Generate certificate
    certificate_id = f"JC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    try:
        # Generate PDF
        pdf_bytes = generate_certificate_pdf(
            volunteer_name=current_user.name,
            completion_date=datetime.utcnow(),
            certificate_id=certificate_id
        )
        
        # Send email with certificate
        email_sent = await send_certificate_email(
            recipient_email=current_user.email,
            recipient_name=current_user.name,
            certificate_pdf=pdf_bytes,
            certificate_id=certificate_id
        )
        
        if email_sent:
            current_user.certificate_sent = True
            
    except Exception as e:
        logger.error(f"Certificate generation/sending failed: {str(e)}")
        # Don't fail the whole request if certificate fails
    
    await db.commit()
    
    return {
        "success": True,
        "status": "verified",
        "score": score,
        "certificate_id": certificate_id if current_user.certificate_sent else None,
        "certificate_sent": current_user.certificate_sent,
        "completed_at": current_user.training_completed_at.isoformat()
    }


# ============== STATS ==============

@router.get("/my-requests")
async def get_my_volunteer_requests(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get requests that this volunteer has offered to help with"""
    from models import Request, Offer
    
    # Get offers made by this volunteer (user_id in Offer table)
    result = await db.execute(
        select(Offer, Request)
        .join(Request, Offer.request_id == Request.id)
        .where(Offer.user_id == current_user.id)
        .order_by(Offer.created_at.desc())
    )
    rows = result.all()
    
    requests = []
    for offer, request in rows:
        requests.append({
            "id": request.id,
            "title": request.title,
            "description": request.description,
            "status": request.status,
            "parish": request.parish,
            "urgency": request.urgency,
            "offer_status": offer.status,
            "offer_id": offer.id,
            "created_at": request.created_at.isoformat() if request.created_at else None
        })
    
    return {"requests": requests}


@router.get("/stats/me")
async def get_my_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current volunteer's statistics"""
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    if not stats:
        return {
            "user_id": current_user.id,
            "name": current_user.name,
            "avatar_url": current_user.avatar_url,
            "points": 0,
            "level": 1,
            "badges": [],
            "requests_completed": 0,
            "people_helped": 0
        }
    
    return {
        "user_id": current_user.id,
        "name": current_user.name,
        "avatar_url": current_user.avatar_url,
        "points": stats.points,
        "level": stats.level,
        "badges": stats.badges or [],
        "requests_completed": stats.requests_completed,
        "people_helped": stats.people_helped
    }


@router.get("/{user_id}/stats")
async def get_volunteer_stats(user_id: str, db: AsyncSession = Depends(get_db)):
    """Get volunteer statistics and achievements"""
    # Get user
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == user_id)
    )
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


# ============== SKILLS ==============

@router.get("/skills/available")
async def get_available_skills():
    """Get list of all available volunteer skills"""
    from models import VOLUNTEER_SKILLS
    return {"skills": VOLUNTEER_SKILLS}


@router.get("/skills/my")
async def get_my_skills(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current volunteer's skills"""
    import json
    
    skills = []
    if current_user.skills:
        try:
            skills = json.loads(current_user.skills)
        except json.JSONDecodeError:
            skills = []
    
    return {
        "user_id": current_user.id,
        "skills": skills
    }


@router.put("/skills/my")
async def update_my_skills(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current volunteer's skills"""
    import json
    from models import VOLUNTEER_SKILLS
    
    skills = data.get("skills", [])
    
    # Validate skills are from the allowed list
    valid_skill_ids = [s['id'] for s in VOLUNTEER_SKILLS]
    validated_skills = [s for s in skills if s in valid_skill_ids]
    
    # Update user skills
    current_user.skills = json.dumps(validated_skills)
    await db.commit()
    
    return {
        "success": True,
        "skills": validated_skills
    }


@router.get("/{user_id}/skills")
async def get_volunteer_skills(user_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific volunteer's skills (public)"""
    import json
    from models import VOLUNTEER_SKILLS
    
    # Get user
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    skills = []
    if user.skills:
        try:
            skill_ids = json.loads(user.skills)
            # Return full skill objects
            skills = [s for s in VOLUNTEER_SKILLS if s['id'] in skill_ids]
        except json.JSONDecodeError:
            skills = []
    
    return {
        "user_id": user_id,
        "name": user.name,
        "skills": skills
    }