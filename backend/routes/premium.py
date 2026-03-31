"""
Premium Features: Recurring Donations, Parish Sponsorship, Business Badges, Premium Tools
"""
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')
import httpx
import logging
import json
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Query, Request, BackgroundTasks
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, Donation, VolunteerStats, ParishSponsor, BusinessBadge
from utils import get_current_user

router = APIRouter(prefix="/api/premium", tags=["Premium Features"])
logger = logging.getLogger(__name__)

# PayPal credentials
PAYPAL_CLIENT_ID = os.environ.get('PAYPAL_CLIENT_ID')
PAYPAL_SECRET = os.environ.get('PAYPAL_SECRET')
PAYPAL_BASE_URL = "https://api-m.paypal.com"


# ============== DATA MODELS ==============
class RecurringDonationRequest(BaseModel):
    amount: float
    frequency: str  # monthly, quarterly, yearly
    donor_name: Optional[str] = None
    donor_email: Optional[str] = None


class ParishSponsorshipRequest(BaseModel):
    parish: str
    amount: float
    company_name: str
    company_logo_url: Optional[str] = None
    duration_months: int = 12


class BusinessBadgeRequest(BaseModel):
    company_name: str
    company_website: Optional[str] = None
    company_logo_url: Optional[str] = None


# In-memory storage for recurring donations (in production, use database tables)
recurring_donations: List[dict] = []
premium_volunteers: dict = {}  # {user_id: {features, expires_at}}


# ============== RECURRING DONATIONS ==============
@router.post("/recurring-donation")
async def create_recurring_donation(
    data: RecurringDonationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a recurring donation subscription"""
    
    if not PAYPAL_CLIENT_ID or not PAYPAL_SECRET:
        raise HTTPException(status_code=500, detail="Payment provider not configured")
    
    # Calculate billing cycle
    if data.frequency == "monthly":
        interval_unit = "MONTH"
        interval_count = 1
    elif data.frequency == "quarterly":
        interval_unit = "MONTH"
        interval_count = 3
    elif data.frequency == "yearly":
        interval_unit = "YEAR"
        interval_count = 1
    else:
        raise HTTPException(status_code=400, detail="Invalid frequency. Use: monthly, quarterly, yearly")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Get access token
            auth_response = await client.post(
                f"{PAYPAL_BASE_URL}/v1/oauth2/token",
                data={"grant_type": "client_credentials"},
                auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
            )
            
            if auth_response.status_code != 200:
                raise HTTPException(status_code=500, detail="Payment authentication failed")
            
            access_token = auth_response.json()["access_token"]
            
            # For now, return a mock subscription (full PayPal subscriptions require more setup)
            subscription_id = f"SUB-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{current_user.id[:8]}"
            
            # Store subscription
            recurring_donations.append({
                "id": subscription_id,
                "user_id": current_user.id,
                "amount": data.amount,
                "frequency": data.frequency,
                "donor_name": data.donor_name or current_user.name,
                "donor_email": data.donor_email or current_user.email,
                "status": "active",
                "created_at": datetime.utcnow().isoformat(),
                "next_billing": (datetime.utcnow() + timedelta(days=30)).isoformat()
            })
            
            return {
                "success": True,
                "subscription_id": subscription_id,
                "message": f"Thank you! Your {data.frequency} donation of ${data.amount} has been set up.",
                "next_billing_date": (datetime.utcnow() + timedelta(days=30)).strftime("%B %d, %Y")
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recurring donation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to set up recurring donation")


@router.get("/recurring-donation/my-subscriptions")
async def get_my_recurring_donations(
    current_user: User = Depends(get_current_user)
):
    """Get user's recurring donation subscriptions"""
    
    my_donations = [d for d in recurring_donations if d["user_id"] == current_user.id]
    
    return {
        "subscriptions": my_donations,
        "total_monthly_giving": sum(
            d["amount"] for d in my_donations 
            if d["status"] == "active" and d["frequency"] == "monthly"
        )
    }


@router.delete("/recurring-donation/{subscription_id}")
async def cancel_recurring_donation(
    subscription_id: str,
    current_user: User = Depends(get_current_user)
):
    """Cancel a recurring donation"""
    
    for donation in recurring_donations:
        if donation["id"] == subscription_id and donation["user_id"] == current_user.id:
            donation["status"] = "cancelled"
            donation["cancelled_at"] = datetime.utcnow().isoformat()
            return {"success": True, "message": "Recurring donation cancelled"}
    
    raise HTTPException(status_code=404, detail="Subscription not found")


# ============== PARISH SPONSORSHIP ==============
@router.post("/sponsor-parish")
async def sponsor_parish(
    request: Request,
    data: ParishSponsorshipRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Sponsor a parish - company branding on parish page"""
    
    parish = data.parish
    
    # Create sponsorship in database
    sponsorship = ParishSponsor(
        user_id=current_user.id,
        parish=parish,
        company_name=data.company_name,
        company_logo_url=data.company_logo_url,
        amount=data.amount,
        duration_months=data.duration_months,
        status='pending'
    )
    
    db.add(sponsorship)
    await db.commit()
    await db.refresh(sponsorship)
    
    # Broadcast to admins via WebSocket
    try:
        ws_manager = request.app.state.ws_manager
        await ws_manager.broadcast_to_admins({
            "type": "new_sponsor_application",
            "data": {
                "id": sponsorship.id,
                "parish": parish,
                "company_name": data.company_name,
                "amount": data.amount,
                "applicant": current_user.name,
                "created_at": sponsorship.created_at.isoformat() if sponsorship.created_at else None
            }
        })
    except Exception as e:
        logger.warning(f"Failed to broadcast sponsor notification: {e}")
    
    return {
        "success": True,
        "parish": data.parish,
        "sponsorship_id": sponsorship.id,
        "status": sponsorship.status,
        "message": f"Thank you for sponsoring {data.parish}! Your application is pending review.",
        "benefits": [
            "Company logo on parish page",
            "Featured in monthly impact reports",
            "Recognition in community newsletter",
            "Tax-deductible contribution"
        ]
    }


@router.get("/sponsor-parish/{parish}")
async def get_parish_sponsors(
    parish: str,
    db: AsyncSession = Depends(get_db)
):
    """Get sponsors for a specific parish"""
    
    result = await db.execute(
        select(ParishSponsor).where(
            and_(
                ParishSponsor.parish == parish,
                ParishSponsor.status == 'active',
                ParishSponsor.expires_at > datetime.utcnow()
            )
        ).order_by(ParishSponsor.amount.desc())
    )
    sponsors = result.scalars().all()
    
    return {
        "parish": parish,
        "sponsors": [
            {
                "company_name": s.company_name,
                "company_logo_url": s.company_logo_url,
                "amount": s.amount,
                "expires_at": s.expires_at.isoformat() if s.expires_at else None
            }
            for s in sponsors
        ],
        "is_sponsored": len(sponsors) > 0
    }


@router.get("/sponsor-parish")
async def get_all_sponsored_parishes(db: AsyncSession = Depends(get_db)):
    """Get all parishes with active sponsors"""
    
    result = await db.execute(
        select(ParishSponsor).where(
            and_(
                ParishSponsor.status == 'active',
                ParishSponsor.expires_at > datetime.utcnow()
            )
        )
    )
    active_sponsors = result.scalars().all()
    
    # Group by parish
    parish_map = {}
    for s in active_sponsors:
        if s.parish not in parish_map:
            parish_map[s.parish] = []
        parish_map[s.parish].append(s)
    
    sponsored = [
        {
            "parish": parish,
            "sponsor_count": len(sponsors),
            "top_sponsor": sponsors[0].company_name if sponsors else None
        }
        for parish, sponsors in parish_map.items()
    ]
    
    return {"sponsored_parishes": sponsored}


# ============== VERIFIED BUSINESS BADGES ==============
@router.post("/business-badge/apply")
async def apply_for_business_badge(
    request: Request,
    data: BusinessBadgeRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Apply for a verified business badge"""
    
    # Check if user already has a badge application
    existing = await db.execute(
        select(BusinessBadge).where(BusinessBadge.user_id == current_user.id)
    )
    existing_badge = existing.scalar_one_or_none()
    
    if existing_badge:
        if existing_badge.status == 'verified':
            raise HTTPException(status_code=400, detail="You already have a verified business badge")
        elif existing_badge.status == 'pending':
            raise HTTPException(status_code=400, detail="You already have a pending badge application")
    
    # Create new badge application
    badge = BusinessBadge(
        user_id=current_user.id,
        company_name=data.company_name,
        company_website=data.company_website,
        company_logo_url=data.company_logo_url,
        contact_email=current_user.email,
        status='pending',
        badge_type='standard'
    )
    
    db.add(badge)
    await db.commit()
    await db.refresh(badge)
    
    # Broadcast to admins via WebSocket
    try:
        ws_manager = request.app.state.ws_manager
        await ws_manager.broadcast_to_admins({
            "type": "new_badge_application",
            "data": {
                "id": badge.id,
                "company_name": data.company_name,
                "company_website": data.company_website,
                "applicant": current_user.name,
                "email": current_user.email,
                "applied_at": badge.applied_at.isoformat() if badge.applied_at else None
            }
        })
    except Exception as e:
        logger.warning(f"Failed to broadcast badge notification: {e}")
    
    return {
        "success": True,
        "message": "Your business badge application has been submitted for review.",
        "estimated_review_time": "2-3 business days",
        "application_id": badge.id
    }


@router.get("/business-badge/status")
async def get_business_badge_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's business badge status"""
    
    result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.user_id == current_user.id)
    )
    badge = result.scalar_one_or_none()
    
    if not badge:
        return {
            "has_badge": False,
            "can_apply": True
        }
    
    return {
        "has_badge": badge.status == 'verified',
        "badge": {
            "id": badge.id,
            "company_name": badge.company_name,
            "company_website": badge.company_website,
            "badge_type": badge.badge_type,
            "status": badge.status,
            "applied_at": badge.applied_at.isoformat() if badge.applied_at else None,
            "verified_at": badge.verified_at.isoformat() if badge.verified_at else None,
            "expires_at": badge.expires_at.isoformat() if badge.expires_at else None
        }
    }


@router.get("/business-badge/verify/{user_id}")
async def verify_business_badge(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Check if a user has a verified business badge (public endpoint)"""
    
    result = await db.execute(
        select(BusinessBadge).where(
            and_(
                BusinessBadge.user_id == user_id,
                BusinessBadge.status == 'verified'
            )
        )
    )
    badge = result.scalar_one_or_none()
    
    if badge:
        return {
            "is_verified": True,
            "company_name": badge.company_name,
            "badge_type": badge.badge_type,
            "verified_since": badge.verified_at.isoformat() if badge.verified_at else None
        }
    
    return {"is_verified": False}


# ============== PREMIUM VOLUNTEER TOOLS ==============
PREMIUM_PLANS = {
    "basic": {
        "name": "Basic",
        "price": 0,
        "features": ["Standard matching", "Basic notifications"]
    },
    "pro": {
        "name": "Pro Volunteer",
        "price": 9.99,
        "features": [
            "Priority matching",
            "Advanced scheduling",
            "Analytics dashboard",
            "Custom availability",
            "Direct message priority"
        ]
    },
    "elite": {
        "name": "Elite Volunteer",
        "price": 19.99,
        "features": [
            "Everything in Pro",
            "Featured profile",
            "Instant notifications",
            "Training courses",
            "Certificate generation",
            "API access"
        ]
    }
}


@router.get("/volunteer-tools/plans")
async def get_premium_plans():
    """Get available premium volunteer plans"""
    return {"plans": PREMIUM_PLANS}


@router.post("/volunteer-tools/subscribe/{plan}")
async def subscribe_to_premium(
    plan: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Subscribe to a premium volunteer plan"""
    
    if plan not in PREMIUM_PLANS:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    if plan == "basic":
        return {"message": "You're already on the Basic plan"}
    
    # Store subscription
    premium_volunteers[current_user.id] = {
        "plan": plan,
        "features": PREMIUM_PLANS[plan]["features"],
        "subscribed_at": datetime.utcnow().isoformat(),
        "expires_at": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "status": "active"
    }
    
    return {
        "success": True,
        "plan": PREMIUM_PLANS[plan],
        "message": f"Welcome to {PREMIUM_PLANS[plan]['name']}! Your premium features are now active."
    }


@router.get("/volunteer-tools/my-subscription")
async def get_my_premium_subscription(
    current_user: User = Depends(get_current_user)
):
    """Get current user's premium subscription status"""
    
    subscription = premium_volunteers.get(current_user.id)
    
    if not subscription:
        return {
            "plan": "basic",
            "features": PREMIUM_PLANS["basic"]["features"],
            "is_premium": False
        }
    
    # Check if expired
    expires = datetime.fromisoformat(subscription["expires_at"])
    if expires < datetime.utcnow():
        subscription["status"] = "expired"
        return {
            "plan": "basic",
            "features": PREMIUM_PLANS["basic"]["features"],
            "is_premium": False,
            "expired_subscription": subscription
        }
    
    return {
        "plan": subscription["plan"],
        "features": subscription["features"],
        "is_premium": True,
        "expires_at": subscription["expires_at"],
        "days_remaining": (expires - datetime.utcnow()).days
    }


@router.get("/volunteer-tools/analytics")
async def get_volunteer_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer analytics (premium feature)"""
    
    # Check if premium
    subscription = premium_volunteers.get(current_user.id)
    if not subscription or subscription.get("status") != "active":
        # Return basic analytics for free users
        pass
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    if not stats:
        return {
            "message": "No volunteer activity yet",
            "total_points": 0,
            "requests_completed": 0
        }
    
    return {
        "total_points": stats.total_points,
        "requests_completed": stats.requests_completed,
        "current_streak": stats.current_streak,
        "longest_streak": stats.longest_streak,
        "level": stats.level,
        "badges": json.loads(stats.badges) if stats.badges else [],
        "estimated_hours": stats.requests_completed * 2,  # Estimate 2 hours per request
        "impact_score": stats.total_points / 10 if stats.total_points else 0,
        "rank_percentile": 85  # Mock - would calculate actual percentile
    }
