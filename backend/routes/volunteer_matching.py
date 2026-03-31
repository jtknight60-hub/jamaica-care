"""
Advanced Volunteer Matching Algorithm
Matches volunteers to help requests based on multiple factors:
- Skills matching
- Location proximity
- Availability windows
- Past performance & ratings
- Response time history
- Urgency-based prioritization
"""
import json
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from database import get_db
from models import User, Request as HelpRequest, VolunteerStats, VolunteerAvailability, VolunteerLocation, Review
from utils import get_current_user

router = APIRouter(prefix="/api/volunteers", tags=["Volunteer Matching"])
logger = logging.getLogger(__name__)

# Skill categories mapped to request categories
SKILL_CATEGORIES = {
    'medical': ['medical', 'health', 'nursing', 'first_aid', 'pharmacy'],
    'transport': ['driving', 'transport', 'delivery', 'errands'],
    'shopping': ['shopping', 'errands', 'grocery'],
    'companionship': ['companionship', 'emotional_support', 'social'],
    'household': ['cleaning', 'maintenance', 'cooking', 'household'],
    'financial': ['financial', 'paperwork', 'legal'],
    'education': ['tutoring', 'education', 'mentoring'],
    'other': ['general', 'other']
}

# Parish coordinates for distance calculation
PARISH_COORDINATES = {
    'kingston': (17.9712, -76.7928),
    'st_andrew': (18.0179, -76.7479),
    'st_catherine': (17.9910, -77.0061),
    'clarendon': (17.9300, -77.2500),
    'manchester': (18.0333, -77.5000),
    'st_elizabeth': (18.0500, -77.7500),
    'westmoreland': (18.2500, -78.1333),
    'hanover': (18.4000, -78.1333),
    'st_james': (18.4667, -77.9167),
    'trelawny': (18.3667, -77.6167),
    'st_ann': (18.4333, -77.2000),
    'st_mary': (18.2667, -76.9000),
    'portland': (18.1833, -76.4500),
    'st_thomas': (17.9500, -76.3500)
}


class MatchScore(BaseModel):
    """Breakdown of match score components"""
    total_score: float
    skill_score: float
    location_score: float
    availability_score: float
    performance_score: float
    response_score: float


class MatchedVolunteer(BaseModel):
    """Volunteer match result"""
    id: str
    name: str
    avatar_url: Optional[str]
    parish: Optional[str]
    is_verified: bool
    match_score: float
    score_breakdown: MatchScore
    distance_km: Optional[float]
    skills: List[str]
    average_rating: Optional[float]
    requests_completed: int
    estimated_response_minutes: Optional[int]


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in km using Haversine formula"""
    import math
    
    R = 6371  # Earth's radius in km
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def get_time_slot_for_hour(hour: int) -> str:
    """Convert hour to time slot name"""
    if 6 <= hour < 12:
        return 'morning'
    elif 12 <= hour < 17:
        return 'afternoon'
    elif 17 <= hour < 21:
        return 'evening'
    else:
        return 'night'


async def calculate_skill_score(
    volunteer_skills: List[str],
    request_category: str
) -> float:
    """Calculate skill match score (0-100)"""
    if not request_category:
        return 50.0  # Neutral if no category
    
    # Get relevant skills for the category
    required_skills = SKILL_CATEGORIES.get(request_category, ['general'])
    
    if not volunteer_skills:
        return 30.0  # Some base score for willingness to help
    
    # Check for matches
    matches = sum(1 for skill in volunteer_skills if skill.lower() in required_skills)
    
    if matches > 0:
        return min(100.0, 50.0 + matches * 25.0)  # 75 for 1 match, 100 for 2+
    
    return 30.0


async def calculate_location_score(
    volunteer_parish: Optional[str],
    request_parish: Optional[str],
    volunteer_lat: Optional[float] = None,
    volunteer_lon: Optional[float] = None,
    request_lat: Optional[float] = None,
    request_lon: Optional[float] = None
) -> Tuple[float, Optional[float]]:
    """Calculate location proximity score (0-100) and distance in km"""
    
    # If we have exact coordinates, use them
    if all([volunteer_lat, volunteer_lon, request_lat, request_lon]):
        distance = calculate_distance(volunteer_lat, volunteer_lon, request_lat, request_lon)
        
        # Score based on distance (closer = higher score)
        if distance <= 5:
            score = 100.0
        elif distance <= 10:
            score = 90.0
        elif distance <= 20:
            score = 75.0
        elif distance <= 50:
            score = 50.0
        else:
            score = max(20.0, 100.0 - distance)
        
        return score, distance
    
    # Fall back to parish-level matching
    if volunteer_parish and request_parish:
        vol_parish = volunteer_parish.lower().replace(' ', '_')
        req_parish = request_parish.lower().replace(' ', '_')
        
        if vol_parish == req_parish:
            return 100.0, 5.0  # Same parish, estimate 5km
        
        # Calculate approximate distance between parish centers
        vol_coords = PARISH_COORDINATES.get(vol_parish)
        req_coords = PARISH_COORDINATES.get(req_parish)
        
        if vol_coords and req_coords:
            distance = calculate_distance(*vol_coords, *req_coords)
            
            if distance <= 20:
                score = 80.0
            elif distance <= 50:
                score = 60.0
            else:
                score = max(20.0, 100.0 - distance)
            
            return score, distance
    
    return 40.0, None  # Unknown location


async def calculate_availability_score(
    volunteer_id: str,
    request_urgency: Optional[str],
    db: AsyncSession
) -> float:
    """Calculate availability match score (0-100)"""
    
    # Get current day and time
    now = datetime.utcnow()
    current_day = now.weekday()  # 0 = Monday
    current_hour = now.hour
    current_slot = get_time_slot_for_hour(current_hour)
    
    # Get volunteer's availability for today
    result = await db.execute(
        select(VolunteerAvailability).where(
            and_(
                VolunteerAvailability.user_id == volunteer_id,
                VolunteerAvailability.day_of_week == current_day,
                VolunteerAvailability.is_available == True
            )
        )
    )
    today_availability = result.scalars().all()
    
    if not today_availability:
        # Check if available tomorrow
        result = await db.execute(
            select(VolunteerAvailability).where(
                and_(
                    VolunteerAvailability.user_id == volunteer_id,
                    VolunteerAvailability.day_of_week == (current_day + 1) % 7,
                    VolunteerAvailability.is_available == True
                )
            )
        )
        tomorrow_availability = result.scalars().all()
        
        if tomorrow_availability:
            return 50.0  # Available tomorrow
        return 20.0  # Not available soon
    
    # Check if currently in an available time slot
    for slot in today_availability:
        try:
            start_hour = int(slot.start_time.split(':')[0])
            end_hour = int(slot.end_time.split(':')[0])
            
            if start_hour <= current_hour < end_hour:
                return 100.0  # Available now!
        except:
            pass
    
    # Available today but not right now
    return 70.0


async def calculate_performance_score(
    volunteer_stats: Optional[VolunteerStats],
    volunteer_id: str,
    db: AsyncSession
) -> Tuple[float, Optional[float]]:
    """Calculate performance score based on history (0-100) and average rating"""
    
    # Get average rating from reviews
    review_result = await db.execute(
        select(func.avg(Review.rating)).where(Review.reviewee_id == volunteer_id)
    )
    avg_rating = review_result.scalar()
    
    if not volunteer_stats:
        # New volunteer - give benefit of doubt
        return 60.0, avg_rating
    
    # Base score from requests completed
    completion_score = min(100.0, 50.0 + volunteer_stats.requests_completed * 5.0)
    
    # Adjust for rating
    if avg_rating:
        rating_modifier = (avg_rating - 3.0) * 10.0  # -20 to +20 based on rating
        completion_score = max(20.0, min(100.0, completion_score + rating_modifier))
    
    # Bonus for level
    level_bonus = min(20.0, volunteer_stats.level * 2.0)
    completion_score = min(100.0, completion_score + level_bonus)
    
    return completion_score, avg_rating


async def calculate_response_score(
    volunteer_stats: Optional[VolunteerStats]
) -> Tuple[float, Optional[int]]:
    """Calculate response time score (0-100) and estimated response minutes"""
    
    if not volunteer_stats:
        return 50.0, 60  # Default to 1 hour for new volunteers
    
    # Estimate based on completion history
    # More completions = likely faster responder
    if volunteer_stats.requests_completed >= 20:
        return 90.0, 15  # Fast responder
    elif volunteer_stats.requests_completed >= 10:
        return 75.0, 30
    elif volunteer_stats.requests_completed >= 5:
        return 60.0, 45
    else:
        return 50.0, 60


async def calculate_match_score(
    volunteer: User,
    volunteer_stats: Optional[VolunteerStats],
    request_category: Optional[str],
    request_parish: Optional[str],
    request_urgency: Optional[str],
    request_lat: Optional[float],
    request_lon: Optional[float],
    db: AsyncSession
) -> Tuple[float, MatchScore, Optional[float], Optional[float], Optional[int]]:
    """
    Calculate overall match score combining all factors
    Returns: (total_score, breakdown, distance_km, avg_rating, response_minutes)
    """
    
    # Extract volunteer skills from profile (stored in JSON) - handle missing column
    volunteer_skills = []
    try:
        if hasattr(volunteer, 'skills') and volunteer.skills:
            volunteer_skills = json.loads(volunteer.skills) if isinstance(volunteer.skills, str) else volunteer.skills
    except:
        pass
    
    # Get volunteer location if sharing
    vol_lat, vol_lon = None, None
    try:
        location_result = await db.execute(
            select(VolunteerLocation).where(
                and_(
                    VolunteerLocation.user_id == volunteer.id,
                    VolunteerLocation.is_active == True  # is_active indicates location sharing
                )
            )
        )
        vol_location = location_result.scalar_one_or_none()
        if vol_location:
            vol_lat, vol_lon = vol_location.latitude, vol_location.longitude
    except:
        pass  # Table might not exist
    
    # Calculate individual scores
    skill_score = await calculate_skill_score(volunteer_skills, request_category)
    
    location_score, distance_km = await calculate_location_score(
        volunteer.parish, request_parish,
        vol_lat, vol_lon, request_lat, request_lon
    )
    
    availability_score = await calculate_availability_score(
        volunteer.id, request_urgency, db
    )
    
    performance_score, avg_rating = await calculate_performance_score(
        volunteer_stats, volunteer.id, db
    )
    
    response_score, response_minutes = await calculate_response_score(volunteer_stats)
    
    # Weighted average based on urgency
    if request_urgency == 'emergency':
        # For emergencies, prioritize availability and location
        weights = {
            'skill': 0.15,
            'location': 0.30,
            'availability': 0.30,
            'performance': 0.15,
            'response': 0.10
        }
    elif request_urgency == 'urgent':
        weights = {
            'skill': 0.20,
            'location': 0.25,
            'availability': 0.25,
            'performance': 0.15,
            'response': 0.15
        }
    else:
        # Normal priority - balanced weights
        weights = {
            'skill': 0.25,
            'location': 0.20,
            'availability': 0.20,
            'performance': 0.20,
            'response': 0.15
        }
    
    total_score = (
        skill_score * weights['skill'] +
        location_score * weights['location'] +
        availability_score * weights['availability'] +
        performance_score * weights['performance'] +
        response_score * weights['response']
    )
    
    # Bonus for verified volunteers
    if volunteer.is_verified:
        total_score = min(100.0, total_score + 5.0)
    
    breakdown = MatchScore(
        total_score=round(total_score, 1),
        skill_score=round(skill_score, 1),
        location_score=round(location_score, 1),
        availability_score=round(availability_score, 1),
        performance_score=round(performance_score, 1),
        response_score=round(response_score, 1)
    )
    
    return total_score, breakdown, distance_km, avg_rating, response_minutes


# ============== API ENDPOINTS ==============

@router.get("/match")
async def match_volunteers(
    parish: Optional[str] = Query(None, description="Parish to filter by"),
    request_id: Optional[str] = Query(None, description="Request ID for context"),
    category: Optional[str] = Query(None, description="Request category"),
    urgency: Optional[str] = Query(None, description="Urgency: normal, urgent, emergency"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """
    Get matched volunteers for a help request
    Uses advanced matching algorithm considering skills, location, availability, and performance
    """
    
    # If request_id provided, get request details
    request_parish = parish
    request_category = category
    request_urgency = urgency or 'normal'
    request_lat, request_lon = None, None
    
    if request_id:
        req_result = await db.execute(
            select(HelpRequest).where(HelpRequest.id == request_id)
        )
        help_request = req_result.scalar_one_or_none()
        if help_request:
            request_parish = help_request.parish or parish
            request_category = help_request.category or category
            request_urgency = help_request.urgency or urgency or 'normal'
    
    # Get all active volunteers
    volunteers_result = await db.execute(
        select(User).where(
            and_(
                User.role == 'volunteer',
                User.is_active == True
            )
        )
    )
    volunteers = volunteers_result.scalars().all()
    
    # Get stats for all volunteers
    stats_result = await db.execute(select(VolunteerStats))
    all_stats = {s.user_id: s for s in stats_result.scalars().all()}
    
    # Calculate match scores
    matched = []
    for vol in volunteers:
        vol_stats = all_stats.get(vol.id)
        
        score, breakdown, distance, rating, response_min = await calculate_match_score(
            vol, vol_stats, request_category, request_parish,
            request_urgency, request_lat, request_lon, db
        )
        
        # Extract skills - handle missing column
        skills = []
        try:
            if hasattr(vol, 'skills') and vol.skills:
                skills = json.loads(vol.skills) if isinstance(vol.skills, str) else vol.skills
        except:
            pass
        
        matched.append(MatchedVolunteer(
            id=vol.id,
            name=vol.name,
            avatar_url=vol.avatar_url,
            parish=vol.parish,
            is_verified=vol.is_verified,
            match_score=score,
            score_breakdown=breakdown,
            distance_km=round(distance, 1) if distance else None,
            skills=skills[:5],  # Limit to 5 skills
            average_rating=round(rating, 1) if rating else None,
            requests_completed=vol_stats.requests_completed if vol_stats else 0,
            estimated_response_minutes=response_min
        ))
    
    # Sort by match score descending
    matched.sort(key=lambda v: v.match_score, reverse=True)
    
    return {
        "volunteers": [v.model_dump() for v in matched[:limit]],
        "parish_filter": request_parish,
        "category": request_category,
        "urgency": request_urgency,
        "total_matched": len(matched),
        "algorithm_version": "2.0"
    }


@router.get("/nearby")
async def get_nearby_volunteers(
    latitude: float = Query(..., description="Request latitude"),
    longitude: float = Query(..., description="Request longitude"),
    radius_km: float = Query(50, ge=1, le=200),
    category: Optional[str] = Query(None),
    urgency: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get volunteers near a specific location
    """
    
    # Get volunteers with location sharing enabled
    result = await db.execute(
        select(User, VolunteerLocation).join(
            VolunteerLocation, VolunteerLocation.user_id == User.id
        ).where(
            and_(
                User.role == 'volunteer',
                User.is_active == True,
                VolunteerLocation.is_active == True,  # is_active indicates location sharing
                VolunteerLocation.latitude.isnot(None),
                VolunteerLocation.longitude.isnot(None)
            )
        )
    )
    results = result.all()
    
    # Filter by distance
    nearby = []
    for user, location in results:
        distance = calculate_distance(
            latitude, longitude,
            location.latitude, location.longitude
        )
        
        if distance <= radius_km:
            nearby.append({
                "user": user,
                "location": location,
                "distance": distance
            })
    
    # Sort by distance
    nearby.sort(key=lambda x: x["distance"])
    
    # Get stats
    stats_result = await db.execute(select(VolunteerStats))
    all_stats = {s.user_id: s for s in stats_result.scalars().all()}
    
    # Build response
    volunteers = []
    for item in nearby[:limit]:
        vol = item["user"]
        vol_stats = all_stats.get(vol.id)
        
        score, breakdown, _, rating, response_min = await calculate_match_score(
            vol, vol_stats, category, None,
            urgency, item["location"].latitude, item["location"].longitude, db
        )
        
        skills = []
        if vol.skills:
            try:
                skills = json.loads(vol.skills) if isinstance(vol.skills, str) else vol.skills
            except:
                pass
        
        volunteers.append({
            "id": vol.id,
            "name": vol.name,
            "avatar_url": vol.avatar_url,
            "parish": vol.parish,
            "is_verified": vol.is_verified,
            "match_score": round(score, 1),
            "distance_km": round(item["distance"], 1),
            "skills": skills[:5],
            "average_rating": round(rating, 1) if rating else None,
            "requests_completed": vol_stats.requests_completed if vol_stats else 0,
            "last_seen": item["location"].last_updated.isoformat() if item["location"].last_updated else None
        })
    
    return {
        "volunteers": volunteers,
        "radius_km": radius_km,
        "center": {"latitude": latitude, "longitude": longitude},
        "total_found": len(volunteers)
    }


@router.get("/recommend/{request_id}")
async def get_recommended_volunteers(
    request_id: str,
    limit: int = Query(5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get AI-recommended volunteers for a specific request
    """
    
    # Get the request
    result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == request_id)
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Use the match endpoint with request context
    return await match_volunteers(
        parish=help_request.parish,
        request_id=request_id,
        category=help_request.category,
        urgency=help_request.urgency,
        limit=limit,
        db=db
    )
