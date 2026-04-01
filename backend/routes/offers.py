"""
Offer routes - volunteer offers on help requests
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Request as HelpRequest, Offer
from schemas import OfferCreate, OfferUpdate
from utils import get_current_user
from email_service import send_offer_notification

router = APIRouter(prefix="/api/offers", tags=["Offers"])


@router.post("")
async def create_offer(
    data: OfferCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create an offer to help with a request"""
    if current_user.role not in ['volunteer', 'admin']:
        raise HTTPException(status_code=403, detail="Only volunteers can make offers")
    
    # Check if request exists
    request_result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == data.request_id).options(selectinload(HelpRequest.user))
    )
    help_request = request_result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Check if already offered
    existing = await db.execute(
        select(Offer).where(
            Offer.request_id == data.request_id,
            Offer.user_id == current_user.id
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="You already offered to help with this request")
    
    offer = Offer(
        request_id=data.request_id,
        user_id=current_user.id,
        message=data.message
    )
    
    db.add(offer)
    await db.commit()
    await db.refresh(offer)
    
    # Notify request owner
    if help_request.user and help_request.user.email:
        background_tasks.add_task(
            send_offer_notification,
            help_request.user.email,
            help_request.user.name,
            current_user.name,
            help_request.title,
            data.message or "I would like to help!",
            offer.id
        )
    
    return {
        "id": offer.id,
        "request_id": offer.request_id,
        "user_id": offer.user_id,
        "message": offer.message,
        "status": offer.status,
        "created_at": offer.created_at.isoformat() if offer.created_at else None
    }


@router.get("")
async def get_offers(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get offers based on user role"""
    if current_user.role == 'user':
        # Users see offers on their requests
        result = await db.execute(
            select(Offer)
            .join(HelpRequest)
            .where(HelpRequest.user_id == current_user.id)
            .options(selectinload(Offer.user), selectinload(Offer.request))
            .order_by(Offer.created_at.desc())
        )
    else:
        # Volunteers/admins see their own offers
        result = await db.execute(
            select(Offer)
            .where(Offer.user_id == current_user.id)
            .options(selectinload(Offer.request))
            .order_by(Offer.created_at.desc())
        )
    
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "request_id": o.request_id,
            "user_id": o.user_id,
            "message": o.message,
            "status": o.status,
            "volunteer": {"name": o.user.name, "avatar_url": o.user.avatar_url} if o.user else None,
            "request": {"title": o.request.title, "status": o.request.status} if o.request else None,
            "created_at": o.created_at.isoformat() if o.created_at else None
        }
        for o in offers
    ]


@router.get("/my")
async def get_my_offers(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's offers (for volunteers)"""
    result = await db.execute(
        select(Offer)
        .where(Offer.user_id == current_user.id)
        .options(selectinload(Offer.request))
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "request_id": o.request_id,
            "message": o.message,
            "status": o.status,
            "request": {
                "title": o.request.title,
                "description": o.request.description,
                "status": o.request.status,
                "parish": o.request.parish
            } if o.request else None,
            "created_at": o.created_at.isoformat() if o.created_at else None
        }
        for o in offers
    ]


@router.get("/request/{request_id}")
async def get_offers_for_request(
    request_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all offers for a specific request"""
    # Verify request exists and user has access
    request_result = await db.execute(
        select(HelpRequest).where(HelpRequest.id == request_id)
    )
    help_request = request_result.scalar_one_or_none()
    
    if not help_request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    # Only request owner or admin can see all offers
    if help_request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.execute(
        select(Offer)
        .where(Offer.request_id == request_id)
        .options(selectinload(Offer.user))
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "user_id": o.user_id,
            "message": o.message,
            "status": o.status,
            "volunteer": {
                "name": o.user.name,
                "avatar_url": o.user.avatar_url,
                "is_verified": o.user.is_verified
            } if o.user else None,
            "created_at": o.created_at.isoformat() if o.created_at else None
        }
        for o in offers
    ]


@router.put("/{offer_id}")
async def update_offer(
    offer_id: str,
    data: OfferUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update an offer's status (accept/reject)"""
    result = await db.execute(
        select(Offer)
        .where(Offer.id == offer_id)
        .options(selectinload(Offer.request), selectinload(Offer.user))
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    # Only request owner can update offer status
    if offer.request.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    offer.status = data.status
    
    # If offer is accepted, update request status and notify volunteer
    if data.status == 'accepted':
        offer.request.status = 'accepted'
        
        # Send push notification to the volunteer
        try:
            from services.notification_triggers import notify_offer_accepted
            background_tasks.add_task(
                notify_offer_accepted,
                volunteer_id=offer.user_id,
                request_id=offer.request_id,
                requester_name=current_user.name,
                request_type=offer.request.category or 'help',
                db=db
            )
        except Exception as e:
            import logging
            logging.warning(f"Failed to queue offer accepted notification: {e}")
    
    await db.commit()
    await db.refresh(offer)
    
    return {
        "id": offer.id,
        "status": offer.status
    }


@router.delete("/{offer_id}")
async def delete_offer(
    offer_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete/withdraw an offer"""
    result = await db.execute(select(Offer).where(Offer.id == offer_id))
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    # Only offer creator or admin can delete
    if offer.user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.delete(offer)
    await db.commit()
    
    return {"success": True}
