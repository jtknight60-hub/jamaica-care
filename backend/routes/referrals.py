"""
Referral Program and Volunteer Matching routes
"""
import uuid
import json
import math
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, Request as HelpRequest, VolunteerStats, VolunteerAvailability, Review, POINT_VALUES
from utils import get_current_user

router = APIRouter(prefix="/api", tags=["Referrals & Matching"])


# ============== REFERRAL PROGRAM ==============
class ReferralCode(BaseModel):
    code: str


class CreateReferralResponse(BaseModel):
    code: str
    referral_link: str
    total_referrals: int
    points_earned: int


# Store referral codes (in production, use database table)
# Format: {code: {user_id, created_at, uses: [{referred_user_id, created_at}]}}
referral_codes: dict = {}
user_referrals: dict = {}  # {user_id: [referred_user_ids]}


@router.get("/referral/my-code")
async def get_my_referral_code(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get or create user's referral code"""
    
    # Check if user already has a code
    for code, data in referral_codes.items():
        if data.get('user_id') == current_user.id:
            return {
                "code": code,
                "referral_link": f"https://jamaica-care.com/register?ref={code}",
                "total_referrals": len(data.get('uses', [])),
                "points_earned": len(data.get('uses', [])) * 50  # 50 points per referral
            }
    
    # Create new code
    code = f"JC{current_user.id[:4].upper()}{uuid.uuid4().hex[:4].upper()}"
    referral_codes[code] = {
        "user_id": current_user.id,
        "created_at": datetime.utcnow().isoformat(),
        "uses": []
    }
    
    return {
        "code": code,
        "referral_link": f"https://jamaica-care.com/register?ref={code}",
        "total_referrals": 0,
        "points_earned": 0
    }


@router.post("/referral/use")
async def use_referral_code(
    data: ReferralCode,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Use a referral code when signing up"""
    
    code = data.code.upper()
    
    if code not in referral_codes:
        raise HTTPException(status_code=404, detail="Invalid referral code")
    
    referrer_id = referral_codes[code]["user_id"]
    
    # Can't refer yourself
    if referrer_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot use your own referral code")
    
    # Check if already referred
    for use in referral_codes[code]["uses"]:
        if use["referred_user_id"] == current_user.id:
            raise HTTPException(status_code=400, detail="You've already used a referral code")
    
    # Record the referral
    referral_codes[code]["uses"].append({
        "referred_user_id": current_user.id,
        "created_at": datetime.utcnow().isoformat()
    })
    
    # Award points to referrer
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == referrer_id)
    )
    stats = stats_result.scalar_one_or_none()
    
    if stats:
        stats.total_points += 50  # Referral bonus
        await db.commit()
    
    return {
        "success": True,
        "message": "Referral code applied! Your friend earned 50 bonus points."
    }


@router.get("/referral/leaderboard")
async def get_referral_leaderboard(
    limit: int = Query(10),
    db: AsyncSession = Depends(get_db)
):
    """Get top referrers"""
    
    # Calculate referral counts
    referral_counts = []
    for code, data in referral_codes.items():
        if data.get('uses'):
            referral_counts.append({
                "user_id": data["user_id"],
                "referrals": len(data["uses"]),
                "points": len(data["uses"]) * 50
            })
    
    # Sort by referrals
    referral_counts.sort(key=lambda x: x["referrals"], reverse=True)
    
    # Get user details
    leaderboard = []
    for i, entry in enumerate(referral_counts[:limit]):
        user_result = await db.execute(
            select(User).where(User.id == entry["user_id"])
        )
        user = user_result.scalar_one_or_none()
        if user:
            leaderboard.append({
                "rank": i + 1,
                "name": user.name,
                "avatar_url": user.avatar_url,
                "referrals": entry["referrals"],
                "points_earned": entry["points"]
            })
    
    return {"leaderboard": leaderboard}


# ============== VOLUNTEER MATCHING ALGORITHM ==============
class MatchRequest(BaseModel):
    request_id: str
    max_results: int = 10


class VolunteerMatch(BaseModel):
    volunteer_id: str
    name: str
    avatar_url: Optional[str]
    match_score: float
    distance_km: Optional[float]
    rating: Optional[float]
    completed_requests: int
    is_verified: bool
    is_available_now: bool
    match_reasons: List[str]


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in km"""
    R = 6371  # Earth's radius in km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


@router.post("/match/find-volunteers")
async def find_matching_volunteers(
    data: MatchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Find best matching volunteers for a help request"""
    
    # Get the request
    request_result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == data.request_id)
    )
    help_request = request_result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Get all active volunteers
    volunteers_result = await db.execute(
        select(User)
        .where(
            and_(
                User.role == 'volunteer',
                User.is_active == True,
                User.id != current_user.id
            )
        )
    )
    volunteers = volunteers_result.scalars().all()
    
    # Score each volunteer
    matches = []
    
    for volunteer in volunteers:
        score = 0.0
        reasons = []
        
        # 1. Location score (40 points max)
        distance_km = None
        if help_request.latitude and help_request.longitude and volunteer.latitude and volunteer.longitude:
            distance_km = haversine_distance(
                help_request.latitude, help_request.longitude,
                volunteer.latitude, volunteer.longitude
            )
            if distance_km <= 5:
                score += 40
                reasons.append("Very close (< 5km)")
            elif distance_km <= 15:
                score += 30
                reasons.append("Nearby (< 15km)")
            elif distance_km <= 30:
                score += 20
                reasons.append("In your area")
            elif distance_km <= 50:
                score += 10
        
        # Same parish bonus
        if help_request.parish and volunteer.parish == help_request.parish:
            score += 15
            reasons.append("Same parish")
        
        # 2. Get volunteer stats
        stats_result = await db.execute(
            select(VolunteerStats).where(VolunteerStats.user_id == volunteer.id)
        )
        stats = stats_result.scalar_one_or_none()
        
        completed_requests = 0
        if stats:
            completed_requests = stats.requests_completed or 0
            # Experience score (20 points max)
            if completed_requests >= 50:
                score += 20
                reasons.append("Expert volunteer (50+ helps)")
            elif completed_requests >= 20:
                score += 15
                reasons.append("Experienced (20+ helps)")
            elif completed_requests >= 5:
                score += 10
                reasons.append("Active helper")
        
        # 3. Verification bonus (10 points)
        if volunteer.is_verified:
            score += 10
            reasons.append("Verified volunteer")
        
        # 4. Check availability
        now = datetime.utcnow()
        day_of_week = now.weekday()
        current_time = now.strftime("%H:%M")
        
        availability_result = await db.execute(
            select(VolunteerAvailability).where(
                and_(
                    VolunteerAvailability.user_id == volunteer.id,
                    VolunteerAvailability.day_of_week == day_of_week,
                    VolunteerAvailability.is_available == True
                )
            )
        )
        availability = availability_result.scalars().all()
        
        is_available_now = False
        for avail in availability:
            if avail.start_time <= current_time <= avail.end_time:
                is_available_now = True
                score += 15
                reasons.append("Available now")
                break
        
        # 5. Rating score (15 points max)
        reviews_result = await db.execute(
            select(func.avg(Review.rating)).where(Review.reviewee_id == volunteer.id)
        )
        avg_rating = reviews_result.scalar()
        
        if avg_rating:
            rating_score = (avg_rating / 5) * 15
            score += rating_score
            if avg_rating >= 4.5:
                reasons.append(f"Highly rated ({avg_rating:.1f}★)")
        
        matches.append({
            "volunteer_id": volunteer.id,
            "name": volunteer.name,
            "avatar_url": volunteer.avatar_url,
            "match_score": round(score, 1),
            "distance_km": round(distance_km, 1) if distance_km else None,
            "rating": round(avg_rating, 1) if avg_rating else None,
            "completed_requests": completed_requests,
            "is_verified": volunteer.is_verified,
            "is_available_now": is_available_now,
            "match_reasons": reasons
        })
    
    # Sort by score
    matches.sort(key=lambda x: x["match_score"], reverse=True)
    
    return {
        "request_id": data.request_id,
        "matches": matches[:data.max_results],
        "total_volunteers_checked": len(volunteers)
    }


@router.get("/match/quick-match/{request_id}")
async def quick_match(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get top 3 best matches quickly"""
    
    result = await find_matching_volunteers(
        MatchRequest(request_id=request_id, max_results=3),
        current_user,
        db
    )
    
    return {
        "top_matches": result["matches"],
        "has_matches": len(result["matches"]) > 0
    }
