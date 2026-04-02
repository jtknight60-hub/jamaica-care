"""
Help Request routes - CRUD operations for help requests
"""
import io
import csv
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Request, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Request as HelpRequest, Offer, REQUEST_CATEGORIES, URGENCY_LEVELS
from schemas import RequestCreate, RequestUpdate
from utils import get_current_user
from email_service import send_help_request_notification

router = APIRouter(prefix="/api/requests", tags=["Requests"])
logger = logging.getLogger(__name__)


@router.get("/categories")
async def get_request_categories():
    """Get available request categories"""
    return {"categories": REQUEST_CATEGORIES}


@router.get("/urgency-levels")
async def get_urgency_levels():
    """Get available urgency levels"""
    return {"urgency_levels": URGENCY_LEVELS}


@router.post("")
async def create_request(
    data: RequestCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new help request"""
    # Auto-triage the request using AI
    triage_result = None
    try:
        from ai_agents import triage_request
        triage_result = await triage_request(
            title=data.title,
            description=data.description,
            user_parish=data.parish
        )
        logger.info(f"AI Triage result: {triage_result}")
    except Exception as e:
        logger.warning(f"AI triage failed: {e}")
    
    # Use AI-suggested category and urgency if not provided
    category = data.category
    urgency = data.urgency or 'medium'
    
    if triage_result:
        if not category and triage_result.get('category'):
            category = triage_result['category']
        if not data.urgency and triage_result.get('urgency'):
            urgency = triage_result['urgency']
    
    help_request = HelpRequest(
        title=data.title,
        description=data.description,
        budget=data.budget,
        parish=data.parish,
        latitude=data.latitude,
        longitude=data.longitude,
        category=category,
        urgency=urgency,
        user_id=current_user.id
    )
    
    db.add(help_request)
    await db.commit()
    await db.refresh(help_request)
    
    # Notify volunteers in the same parish about the new request
    if data.parish:
        frontend_url = request.headers.get('origin', 'https://jamaica-care.com')
        
        # Get volunteers in the same parish
        volunteers_result = await db.execute(
            select(User).where(
                User.role == 'volunteer',
                User.is_active == True,
                User.parish == data.parish
            )
        )
        volunteers = volunteers_result.scalars().all()
        
        # Send email to each volunteer in background
        for volunteer in volunteers:
            if volunteer.email and volunteer.id != current_user.id:
                background_tasks.add_task(
                    send_help_request_notification,
                    volunteer.email,
                    volunteer.name,
                    data.title,
                    data.description,
                    data.parish,
                    current_user.name,
                    help_request.id,
                    frontend_url
                )
        
        # Send push notifications to volunteers in the area
        try:
            from services.notification_triggers import notify_new_help_request_in_area
            background_tasks.add_task(
                notify_new_help_request_in_area,
                request_id=help_request.id,
                parish=data.parish,
                request_type=data.category or 'general',
                urgency=data.urgency or 'medium',
                db=db
            )
        except Exception as e:
            logger.warning(f"Failed to queue push notifications: {e}")
    
    return {
        "id": help_request.id,
        "title": help_request.title,
        "description": help_request.description,
        "status": help_request.status,
        "budget": help_request.budget,
        "is_featured": help_request.is_featured,
        "parish": help_request.parish,
        "latitude": help_request.latitude,
        "longitude": help_request.longitude,
        "category": help_request.category,
        "urgency": help_request.urgency,
        "user_id": help_request.user_id,
        "created_at": help_request.created_at.isoformat() if help_request.created_at else None
    }


@router.get("")
async def get_requests(
    status: str = None,
    parish: str = None,
    category: str = None,
    urgency: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all requests with optional filters"""
    query = select(HelpRequest).options(selectinload(HelpRequest.user))
    
    if current_user.role == 'user':
        query = query.where(HelpRequest.user_id == current_user.id)
    
    if status:
        query = query.where(HelpRequest.status == status)
    if parish:
        query = query.where(HelpRequest.parish == parish)
    if category:
        query = query.where(HelpRequest.category == category)
    if urgency:
        query = query.where(HelpRequest.urgency == urgency)
    
    query = query.order_by(HelpRequest.created_at.desc())
    
    result = await db.execute(query)
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "is_featured": r.is_featured,
            "parish": r.parish,
            "category": r.category,
            "urgency": r.urgency,
            "user_id": r.user_id,
            "User": {"name": r.user.name, "avatar_url": r.user.avatar_url} if r.user else None,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in requests
    ]


@router.get("/user/{user_id}")
async def get_requests_by_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get requests by a specific user with volunteer info"""
    # Only allow users to see their own requests, or admins/volunteers to see any
    if current_user.role == 'user' and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.execute(
        select(HelpRequest)
        .where(HelpRequest.user_id == user_id)
        .options(
            selectinload(HelpRequest.user),
            selectinload(HelpRequest.offers).selectinload(Offer.user)
        )
        .order_by(HelpRequest.created_at.desc())
    )
    requests = result.scalars().all()
    
    response = []
    for r in requests:
        # Find accepted offer (the volunteer)
        accepted_offer = next((o for o in r.offers if o.status == 'accepted'), None)
        volunteer_info = None
        if accepted_offer and accepted_offer.user:
            volunteer_info = {
                "id": accepted_offer.user.id,
                "name": accepted_offer.user.name,
                "is_verified": accepted_offer.user.is_verified
            }
        
        response.append({
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "budget": r.budget,
            "parish": r.parish,
            "category": r.category,
            "urgency": r.urgency,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "volunteer_id": volunteer_info["id"] if volunteer_info else None,
            "volunteer_name": volunteer_info["name"] if volunteer_info else None,
            "volunteer_is_verified": volunteer_info["is_verified"] if volunteer_info else None
        })
    
    return response


@router.get("/parish/{parish_id}")
async def get_requests_by_parish(
    parish_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get requests by parish"""
    result = await db.execute(
        select(HelpRequest)
        .where(HelpRequest.parish == parish_id)
        .options(selectinload(HelpRequest.user))
        .order_by(HelpRequest.created_at.desc())
    )
    requests = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "parish": r.parish,
            "category": r.category,
            "urgency": r.urgency,
            "User": {"name": r.user.name} if r.user else None,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in requests
    ]


@router.get("/export")
async def export_requests(
    format: str = "csv",
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Export user's request history as CSV or JSON"""
    # Get user's requests
    if current_user.role == 'user':
        result = await db.execute(
            select(HelpRequest).where(HelpRequest.user_id == current_user.id).order_by(HelpRequest.created_at.desc())
        )
    else:
        # Volunteers/admins get all requests they've offered to help with
        offers_result = await db.execute(
            select(Offer.request_id).where(Offer.user_id == current_user.id)
        )
        request_ids = [r[0] for r in offers_result.fetchall()]
        result = await db.execute(
            select(HelpRequest).where(HelpRequest.id.in_(request_ids)).order_by(HelpRequest.created_at.desc())
        )
    
    requests = result.scalars().all()
    
    if format == "json":
        return {
            "requests": [
                {
                    "id": req.id,
                    "title": req.title,
                    "description": req.description,
                    "status": req.status,
                    "category": req.category,
                    "urgency": req.urgency,
                    "parish": req.parish,
                    "created_at": req.created_at.isoformat() if req.created_at else None
                }
                for req in requests
            ],
            "exported_at": datetime.utcnow().isoformat()
        }
    else:
        # CSV format
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Title", "Description", "Status", "Category", "Urgency", "Parish", "Created At"])
        
        for req in requests:
            writer.writerow([
                req.id,
                req.title,
                req.description,
                req.status,
                req.category or "",
                req.urgency or "",
                req.parish or "",
                req.created_at.isoformat() if req.created_at else ""
            ])
        
        csv_content = output.getvalue()
        
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=jamaica_care_requests_{datetime.utcnow().strftime('%Y%m%d')}.csv"}
        )


@router.get("/{request_id}")
async def get_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific request by ID"""
    result = await db.execute(
        select(HelpRequest)
        .where(HelpRequest.id == request_id)
        .options(selectinload(HelpRequest.user), selectinload(HelpRequest.offers))
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    return {
        "id": help_request.id,
        "title": help_request.title,
        "description": help_request.description,
        "status": help_request.status,
        "budget": help_request.budget,
        "is_featured": help_request.is_featured,
        "parish": help_request.parish,
        "latitude": help_request.latitude,
        "longitude": help_request.longitude,
        "category": help_request.category,
        "urgency": help_request.urgency,
        "user_id": help_request.user_id,
        "User": {"name": help_request.user.name, "avatar_url": help_request.user.avatar_url} if help_request.user else None,
        "offers_count": len(help_request.offers) if help_request.offers else 0,
        "created_at": help_request.created_at.isoformat() if help_request.created_at else None
    }


@router.put("/{request_id}")
async def update_request(
    request_id: str,
    data: RequestUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a request"""
    result = await db.execute(
        select(HelpRequest)
        .where(HelpRequest.id == request_id)
        .options(selectinload(HelpRequest.offers))
    )
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Only owner or admin can update
    if help_request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    old_status = help_request.status
    
    if data.title is not None:
        help_request.title = data.title
    if data.description is not None:
        help_request.description = data.description
    if data.status is not None:
        help_request.status = data.status
    if data.budget is not None:
        help_request.budget = data.budget
    if data.parish is not None:
        help_request.parish = data.parish
    if data.category is not None:
        help_request.category = data.category
    if data.urgency is not None:
        help_request.urgency = data.urgency
    
    await db.commit()
    await db.refresh(help_request)
    
    # If request was marked as completed, notify the volunteer
    if data.status == 'completed' and old_status != 'completed':
        # Find the accepted offer (the volunteer who helped)
        accepted_offer = next((o for o in help_request.offers if o.status == 'accepted'), None)
        if accepted_offer:
            # Update offer status to completed too
            accepted_offer.status = 'completed'
            await db.commit()
            
            # Send push notification to volunteer
            try:
                from services.notification_triggers import notify_offer_completed
                background_tasks.add_task(
                    notify_offer_completed,
                    volunteer_id=accepted_offer.user_id,
                    request_type=help_request.category or 'help',
                    points_earned=25,  # Base points for completing a task
                    db=db
                )
            except Exception as e:
                logger.warning(f"Failed to queue completion notification: {e}")
    
    return {
        "id": help_request.id,
        "title": help_request.title,
        "description": help_request.description,
        "status": help_request.status,
        "category": help_request.category,
        "urgency": help_request.urgency
    }


@router.delete("/{request_id}")
async def delete_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a request"""
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
    help_request = result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if help_request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.delete(help_request)
    await db.commit()
    
    return {"success": True}
