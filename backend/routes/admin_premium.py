"""
Admin routes for managing Parish Sponsors and Business Badges
"""
import json
import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, ParishSponsor, BusinessBadge, Notification
from utils import get_current_user
from email_service import (
    send_sponsor_approved_email,
    send_sponsor_rejected_email,
    send_badge_verified_email,
    send_badge_rejected_email,
    send_badge_revoked_email
)

router = APIRouter(prefix="/api/admin", tags=["Admin Premium"])
logger = logging.getLogger(__name__)


def require_admin(current_user: User = Depends(get_current_user)):
    """Dependency to ensure user is admin"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ============== PARISH SPONSORS ADMIN ==============

class SponsorApprovalRequest(BaseModel):
    admin_notes: Optional[str] = None


@router.get("/sponsors")
async def get_all_sponsors(
    status: Optional[str] = Query(None, description="Filter by status: pending, active, expired, rejected"),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get all parish sponsors with optional status filter"""
    
    query = select(ParishSponsor).order_by(ParishSponsor.created_at.desc())
    
    if status:
        query = query.where(ParishSponsor.status == status)
    
    result = await db.execute(query)
    sponsors = result.scalars().all()
    
    return {
        "sponsors": [
            {
                "id": s.id,
                "user_id": s.user_id,
                "parish": s.parish,
                "company_name": s.company_name,
                "company_logo_url": s.company_logo_url,
                "amount": s.amount,
                "duration_months": s.duration_months,
                "status": s.status,
                "created_at": s.created_at.isoformat() if s.created_at else None,
                "expires_at": s.expires_at.isoformat() if s.expires_at else None,
                "approved_at": s.approved_at.isoformat() if s.approved_at else None
            }
            for s in sponsors
        ]
    }


@router.get("/sponsors/stats")
async def get_sponsor_stats(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get sponsor statistics for admin dashboard"""
    
    # Count by status
    pending_result = await db.execute(
        select(func.count(ParishSponsor.id)).where(
            or_(ParishSponsor.status == 'pending', ParishSponsor.status == 'pending_payment')
        )
    )
    pending_count = pending_result.scalar() or 0
    
    active_result = await db.execute(
        select(func.count(ParishSponsor.id)).where(ParishSponsor.status == 'active')
    )
    active_count = active_result.scalar() or 0
    
    # Total revenue from active sponsors
    revenue_result = await db.execute(
        select(func.sum(ParishSponsor.amount)).where(ParishSponsor.status == 'active')
    )
    total_revenue = revenue_result.scalar() or 0
    
    return {
        "pending_count": pending_count,
        "active_count": active_count,
        "total_revenue": float(total_revenue)
    }


@router.put("/sponsors/{sponsor_id}/approve")
async def approve_sponsor(
    sponsor_id: str,
    background_tasks: BackgroundTasks,
    data: SponsorApprovalRequest = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Approve a parish sponsorship application"""
    
    result = await db.execute(
        select(ParishSponsor).where(ParishSponsor.id == sponsor_id)
    )
    sponsor = result.scalar_one_or_none()
    
    if not sponsor:
        raise HTTPException(status_code=404, detail="Sponsor not found")
    
    # Get sponsor's user info for email
    user_result = await db.execute(
        select(User).where(User.id == sponsor.user_id)
    )
    sponsor_user = user_result.scalar_one_or_none()
    
    # Update status
    sponsor.status = 'active'
    sponsor.approved_at = datetime.utcnow()
    sponsor.approved_by = current_user.id
    sponsor.expires_at = datetime.utcnow() + timedelta(days=30 * sponsor.duration_months)
    
    # Create notification for the sponsor
    notification = Notification(
        user_id=sponsor.user_id,
        type="sponsor_approved",
        title="Parish Sponsorship Approved!",
        message=f"Your sponsorship of {sponsor.parish} has been approved. Thank you for your support!",
        data=json.dumps({"sponsor_id": sponsor.id, "parish": sponsor.parish})
    )
    db.add(notification)
    
    await db.commit()
    
    # Send email notification in background
    if sponsor_user and sponsor_user.email:
        background_tasks.add_task(
            send_sponsor_approved_email,
            user_email=sponsor_user.email,
            user_name=sponsor_user.name,
            company_name=sponsor.company_name,
            parish=sponsor.parish,
            amount=sponsor.amount,
            expires_at=sponsor.expires_at.strftime("%B %d, %Y") if sponsor.expires_at else "N/A"
        )
    
    logger.info(f"Sponsor {sponsor_id} approved by admin {current_user.id}")
    
    return {"success": True, "message": "Sponsorship approved", "sponsor_id": sponsor_id}


@router.put("/sponsors/{sponsor_id}/reject")
async def reject_sponsor(
    sponsor_id: str,
    background_tasks: BackgroundTasks,
    data: SponsorApprovalRequest = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Reject a parish sponsorship application"""
    
    result = await db.execute(
        select(ParishSponsor).where(ParishSponsor.id == sponsor_id)
    )
    sponsor = result.scalar_one_or_none()
    
    if not sponsor:
        raise HTTPException(status_code=404, detail="Sponsor not found")
    
    # Get sponsor's user info for email
    user_result = await db.execute(
        select(User).where(User.id == sponsor.user_id)
    )
    sponsor_user = user_result.scalar_one_or_none()
    
    sponsor.status = 'rejected'
    
    # Create notification
    notification = Notification(
        user_id=sponsor.user_id,
        type="sponsor_rejected",
        title="Parish Sponsorship Update",
        message=f"Your sponsorship application for {sponsor.parish} could not be approved at this time.",
        data=json.dumps({"sponsor_id": sponsor.id})
    )
    db.add(notification)
    
    await db.commit()
    
    # Send email notification in background
    if sponsor_user and sponsor_user.email:
        background_tasks.add_task(
            send_sponsor_rejected_email,
            user_email=sponsor_user.email,
            user_name=sponsor_user.name,
            company_name=sponsor.company_name,
            parish=sponsor.parish
        )
    
    return {"success": True, "message": "Sponsorship rejected", "sponsor_id": sponsor_id}


# ============== BUSINESS BADGES ADMIN ==============

class BadgeApprovalRequest(BaseModel):
    badge_type: Optional[str] = "standard"  # standard, gold, platinum
    admin_notes: Optional[str] = None


@router.get("/badges")
async def get_all_badges(
    status: Optional[str] = Query(None, description="Filter by status: pending, verified, rejected"),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get all business badge applications"""
    
    query = select(BusinessBadge).order_by(BusinessBadge.applied_at.desc())
    
    if status:
        query = query.where(BusinessBadge.status == status)
    
    result = await db.execute(query)
    badges = result.scalars().all()
    
    return {
        "applications": [
            {
                "id": b.id,
                "user_id": b.user_id,
                "company_name": b.company_name,
                "company_website": b.company_website,
                "company_logo_url": b.company_logo_url,
                "contact_name": b.contact_name,
                "contact_email": b.contact_email,
                "badge_type": b.badge_type,
                "status": b.status,
                "applied_at": b.applied_at.isoformat() if b.applied_at else None,
                "verified_at": b.verified_at.isoformat() if b.verified_at else None,
                "expires_at": b.expires_at.isoformat() if b.expires_at else None,
                "admin_notes": b.admin_notes
            }
            for b in badges
        ]
    }


@router.get("/badges/stats")
async def get_badge_stats(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get business badge statistics"""
    
    pending_result = await db.execute(
        select(func.count(BusinessBadge.id)).where(BusinessBadge.status == 'pending')
    )
    pending_count = pending_result.scalar() or 0
    
    verified_result = await db.execute(
        select(func.count(BusinessBadge.id)).where(BusinessBadge.status == 'verified')
    )
    verified_count = verified_result.scalar() or 0
    
    # Calculate annual revenue from badges
    # standard: $99, gold: $249, platinum: $499
    badge_prices = {'standard': 99, 'gold': 249, 'platinum': 499}
    
    badges_result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.status == 'verified')
    )
    verified_badges = badges_result.scalars().all()
    
    annual_revenue = sum(badge_prices.get(b.badge_type, 99) for b in verified_badges)
    
    return {
        "pending_count": pending_count,
        "verified_count": verified_count,
        "annual_revenue": annual_revenue
    }


@router.put("/badges/{badge_id}/verify")
async def verify_badge(
    badge_id: str,
    background_tasks: BackgroundTasks,
    data: BadgeApprovalRequest = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Verify a business badge application"""
    
    result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.id == badge_id)
    )
    badge = result.scalar_one_or_none()
    
    if not badge:
        raise HTTPException(status_code=404, detail="Badge application not found")
    
    # Get badge user info for email
    user_result = await db.execute(
        select(User).where(User.id == badge.user_id)
    )
    badge_user = user_result.scalar_one_or_none()
    
    badge.status = 'verified'
    badge.verified_at = datetime.utcnow()
    badge.verified_by = current_user.id
    badge.expires_at = datetime.utcnow() + timedelta(days=365)  # 1 year
    
    if data and data.badge_type:
        badge.badge_type = data.badge_type
    if data and data.admin_notes:
        badge.admin_notes = data.admin_notes
    
    # Create notification
    notification = Notification(
        user_id=badge.user_id,
        type="badge_verified",
        title="Business Badge Verified!",
        message=f"Congratulations! Your {badge.badge_type.title()} business badge has been verified.",
        data=json.dumps({"badge_id": badge.id, "badge_type": badge.badge_type})
    )
    db.add(notification)
    
    await db.commit()
    
    # Send email notification in background
    if badge_user and badge_user.email:
        background_tasks.add_task(
            send_badge_verified_email,
            user_email=badge_user.email,
            user_name=badge_user.name,
            company_name=badge.company_name,
            badge_type=badge.badge_type,
            expires_at=badge.expires_at.strftime("%B %d, %Y") if badge.expires_at else "N/A"
        )
    
    logger.info(f"Badge {badge_id} verified by admin {current_user.id}")
    
    return {"success": True, "message": "Business badge verified", "badge_id": badge_id}


@router.put("/badges/{badge_id}/reject")
async def reject_badge(
    badge_id: str,
    background_tasks: BackgroundTasks,
    data: BadgeApprovalRequest = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Reject a business badge application"""
    
    result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.id == badge_id)
    )
    badge = result.scalar_one_or_none()
    
    if not badge:
        raise HTTPException(status_code=404, detail="Badge application not found")
    
    # Get badge user info for email
    user_result = await db.execute(
        select(User).where(User.id == badge.user_id)
    )
    badge_user = user_result.scalar_one_or_none()
    
    badge.status = 'rejected'
    if data and data.admin_notes:
        badge.admin_notes = data.admin_notes
    
    # Create notification
    notification = Notification(
        user_id=badge.user_id,
        type="badge_rejected",
        title="Business Badge Application Update",
        message="Your business badge application could not be approved at this time.",
        data=json.dumps({"badge_id": badge.id})
    )
    db.add(notification)
    
    await db.commit()
    
    # Send email notification in background
    if badge_user and badge_user.email:
        background_tasks.add_task(
            send_badge_rejected_email,
            user_email=badge_user.email,
            user_name=badge_user.name,
            company_name=badge.company_name
        )
    
    return {"success": True, "message": "Badge application rejected", "badge_id": badge_id}


@router.put("/badges/{badge_id}/revoke")
async def revoke_badge(
    badge_id: str,
    background_tasks: BackgroundTasks,
    data: BadgeApprovalRequest = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Revoke a verified business badge"""
    
    result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.id == badge_id)
    )
    badge = result.scalar_one_or_none()
    
    if not badge:
        raise HTTPException(status_code=404, detail="Badge not found")
    
    # Get badge user info for email
    user_result = await db.execute(
        select(User).where(User.id == badge.user_id)
    )
    badge_user = user_result.scalar_one_or_none()
    
    badge.status = 'revoked'
    if data and data.admin_notes:
        badge.admin_notes = data.admin_notes
    
    # Create notification
    notification = Notification(
        user_id=badge.user_id,
        type="badge_revoked",
        title="Business Badge Revoked",
        message="Your business badge has been revoked. Please contact support for more information.",
        data=json.dumps({"badge_id": badge.id})
    )
    db.add(notification)
    
    await db.commit()
    
    # Send email notification in background
    if badge_user and badge_user.email:
        background_tasks.add_task(
            send_badge_revoked_email,
            user_email=badge_user.email,
            user_name=badge_user.name,
            company_name=badge.company_name
        )
    
    return {"success": True, "message": "Badge revoked", "badge_id": badge_id}
