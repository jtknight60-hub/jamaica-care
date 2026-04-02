"""
AI Agents API Routes
Provides endpoints for all AI agent functionality
"""
import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List, Dict

from database import get_db
from models import User, Request as HelpRequest, VolunteerStats
from utils import get_current_user
from ai_agents import (
    match_volunteers_to_request,
    triage_request,
    handle_sos_message,
    coach_volunteer,
    assist_donor,
    suggest_donation_amount,
    moderate_content,
    translate_content
)

router = APIRouter(prefix="/api/ai", tags=["AI Agents"])
logger = logging.getLogger(__name__)


# ============== REQUEST MODELS ==============

class MatchRequest(BaseModel):
    request_id: str


class TriageRequest(BaseModel):
    title: str
    description: str
    parish: Optional[str] = None


class SOSMessage(BaseModel):
    message: str
    session_id: Optional[str] = None  # For multi-turn conversations
    conversation_history: Optional[List[Dict]] = None


class CoachQuestion(BaseModel):
    question: str
    session_id: Optional[str] = None  # For multi-turn conversations
    conversation_history: Optional[List[Dict]] = None


class DonorQuestion(BaseModel):
    question: str
    session_id: Optional[str] = None  # For multi-turn conversations


class DonationSuggestionRequest(BaseModel):
    conversation_context: str
    interests: Optional[List[str]] = None
    session_id: Optional[str] = None


class ModerateRequest(BaseModel):
    content: str
    content_type: Optional[str] = "message"


class TranslateRequest(BaseModel):
    content: str
    target_language: str = "en"
    source_language: Optional[str] = None


# ============== AGENT 1: SMART HELP MATCHING ==============

@router.post("/match-volunteers")
async def api_match_volunteers(
    data: MatchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Find the best volunteer matches for a help request"""
    # Get the request
    result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == data.request_id)
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Get available volunteers in the same parish first, then others
    volunteers_result = await db.execute(
        select(User).where(
            User.role == 'volunteer',
            User.is_active == True
        )
    )
    volunteers = volunteers_result.scalars().all()
    
    # Get volunteer stats
    volunteer_data = []
    for v in volunteers:
        stats_result = await db.execute(
            select(VolunteerStats).where(VolunteerStats.user_id == v.id)
        )
        stats = stats_result.scalar_one_or_none()
        
        volunteer_data.append({
            "id": v.id,
            "name": v.name,
            "parish": v.parish,
            "skills": v.skills.split(',') if v.skills else [],
            "rating": stats.level if stats else 1,  # Use level as a rating proxy
            "completed_tasks": stats.requests_completed if stats else 0,
            "total_points": stats.total_points if stats else 0
        })
    
    # Build request data
    request_data = {
        "title": help_request.title,
        "description": help_request.description,
        "category": help_request.category,
        "parish": help_request.parish,
        "urgency": help_request.urgency
    }
    
    # Get AI matches
    matches = await match_volunteers_to_request(request_data, volunteer_data)
    
    return {
        "request_id": data.request_id,
        "matches": matches.get("matches", []),
        "recommendation": matches.get("recommendation", ""),
        "total_volunteers_considered": len(volunteer_data)
    }


# ============== AGENT 2: REQUEST TRIAGE ==============

@router.post("/triage-request")
async def api_triage_request(
    data: TriageRequest,
    current_user: User = Depends(get_current_user)
):
    """Analyze and categorize a help request"""
    result = await triage_request(
        title=data.title,
        description=data.description,
        user_parish=data.parish or current_user.parish
    )
    
    return {
        "triage": result,
        "timestamp": result.get("timestamp")
    }


# ============== AGENT 3: SOS RESPONSE ==============

@router.post("/sos-chat")
async def api_sos_chat(
    data: SOSMessage,
    current_user: User = Depends(get_current_user)
):
    """Handle SOS emergency chat messages"""
    # Generate session ID from user ID if not provided (for multi-turn)
    session_id = data.session_id or f"sos_{current_user.id}"
    
    result = await handle_sos_message(
        user_message=data.message,
        conversation_history=data.conversation_history,
        user_location=current_user.parish,
        session_id=session_id
    )
    
    return {
        "response": result.get("response"),
        "urgency": result.get("urgency", "emergency"),
        "user_id": current_user.id,
        "user_name": current_user.name,
        "session_id": session_id
    }


# ============== AGENT 4: VOLUNTEER COACH ==============

@router.post("/coach")
async def api_volunteer_coach(
    data: CoachQuestion,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get coaching and guidance as a volunteer"""
    # Generate session ID from user ID if not provided (for multi-turn)
    session_id = data.session_id or f"coach_{current_user.id}"
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    volunteer_info = {
        "name": current_user.name,
        "training_completed": getattr(current_user, 'training_completed', False),
        "tasks_completed": stats.requests_completed if stats else 0,
        "level": stats.level if stats else 1
    }
    
    response = await coach_volunteer(
        question=data.question,
        volunteer_info=volunteer_info,
        conversation_history=data.conversation_history,
        session_id=session_id
    )
    
    return {
        "response": response,
        "volunteer_level": volunteer_info.get("level", 1),
        "session_id": session_id
    }


# ============== AGENT 5: DONATION ASSISTANT ==============

@router.post("/donation-assist")
async def api_donation_assist(
    data: DonorQuestion,
    db: AsyncSession = Depends(get_db)
):
    """Get assistance with donation questions (public endpoint)"""
    from sqlalchemy import func
    from models import Donation
    import uuid
    
    # Generate session ID if not provided (for multi-turn)
    session_id = data.session_id or f"donor_{uuid.uuid4().hex[:8]}"
    
    # Get platform stats for context
    try:
        volunteers_count = await db.scalar(
            select(func.count(User.id)).where(User.role == 'volunteer')
        )
        requests_completed = await db.scalar(
            select(func.count(HelpRequest.id)).where(HelpRequest.status == 'completed')
        )
        total_donations = await db.scalar(
            select(func.sum(Donation.amount))
        ) or 0
        
        donation_stats = {
            "volunteers": volunteers_count or 0,
            "completed_requests": requests_completed or 0,
            "total_donations": float(total_donations),
            "people_helped": requests_completed or 0
        }
    except:
        donation_stats = {}
    
    response = await assist_donor(
        question=data.question,
        donation_stats=donation_stats,
        session_id=session_id
    )
    
    return {
        "response": response,
        "session_id": session_id
    }


@router.post("/donation-suggest")
async def api_donation_suggest(
    data: DonationSuggestionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Get AI-powered donation amount suggestion based on conversation context (public endpoint)"""
    import uuid
    
    # Generate session ID if not provided
    session_id = data.session_id or f"suggest_{uuid.uuid4().hex[:8]}"
    
    result = await suggest_donation_amount(
        conversation_context=data.conversation_context,
        donor_interests=data.interests,
        session_id=session_id
    )
    
    return {
        "suggestion": result,
        "session_id": session_id
    }


# ============== AGENT 6: CONTENT MODERATION ==============

@router.post("/moderate")
async def api_moderate_content(
    data: ModerateRequest,
    current_user: User = Depends(get_current_user)
):
    """Moderate user-generated content"""
    result = await moderate_content(
        content=data.content,
        content_type=data.content_type
    )
    
    return {
        "moderation": result,
        "content_length": len(data.content)
    }


# ============== AGENT 7: TRANSLATION ==============

@router.post("/translate")
async def api_translate(
    data: TranslateRequest,
    current_user: User = Depends(get_current_user)
):
    """Translate content between languages"""
    result = await translate_content(
        content=data.content,
        target_language=data.target_language,
        source_language=data.source_language
    )
    
    return {
        "original": data.content,
        "translation": result.get("translation"),
        "source_language": result.get("source_language"),
        "target_language": result.get("target_language"),
        "confidence": result.get("confidence", 0)
    }


# ============== UTILITY ENDPOINTS ==============

@router.get("/status")
async def ai_agents_status():
    """Check the status of AI agents"""
    import os
    api_key_set = bool(os.environ.get('EMERGENT_API_KEY'))
    
    return {
        "agents": [
            {"name": "Smart Help Matching", "endpoint": "/api/ai/match-volunteers", "status": "active"},
            {"name": "Request Triage", "endpoint": "/api/ai/triage-request", "status": "active"},
            {"name": "SOS Response", "endpoint": "/api/ai/sos-chat", "status": "active"},
            {"name": "Volunteer Coach", "endpoint": "/api/ai/coach", "status": "active"},
            {"name": "Donation Assistant", "endpoint": "/api/ai/donation-assist", "status": "active"},
            {"name": "Content Moderation", "endpoint": "/api/ai/moderate", "status": "active"},
            {"name": "Translation", "endpoint": "/api/ai/translate", "status": "active"}
        ],
        "llm_configured": api_key_set,
        "model": "gpt-4o-mini"
    }
