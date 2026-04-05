"""
Corporate Volunteer Programs - API Routes
"""
import secrets
import json
from datetime import datetime, timedelta, timezone
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, EmailStr

from database import get_db
from models import User
from models_corporate import (
    Company, CompanyMember, CompanyInvite, 
    TeamEvent, TeamEventParticipant, CorporatePlan
)
from utils import get_current_user

router = APIRouter(prefix="/api/corporate", tags=["Corporate"])


# ============== SCHEMAS ==============

class CompanyRegister(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    address: Optional[str] = None
    parish: Optional[str] = None


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    address: Optional[str] = None
    parish: Optional[str] = None


class InviteCreate(BaseModel):
    email: Optional[str] = None
    max_uses: int = 1
    expires_days: int = 7


class TeamEventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    event_date: datetime
    duration_hours: float = 2
    location: Optional[str] = None
    parish: Optional[str] = None
    max_participants: int = 0
    category: Optional[str] = None


class TeamEventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[datetime] = None
    duration_hours: Optional[float] = None
    location: Optional[str] = None
    parish: Optional[str] = None
    max_participants: Optional[int] = None
    category: Optional[str] = None
    status: Optional[str] = None


# ============== HELPER FUNCTIONS ==============

def generate_invite_code():
    """Generate a unique invite code"""
    return secrets.token_urlsafe(8).upper()[:10]


async def get_user_company(user_id: str, db: AsyncSession) -> Optional[CompanyMember]:
    """Get user's company membership"""
    result = await db.execute(
        select(CompanyMember)
        .where(CompanyMember.user_id == user_id, CompanyMember.is_active == True)
        .options(selectinload(CompanyMember.company))
    )
    return result.scalar_one_or_none()


async def is_company_admin(user_id: str, company_id: str, db: AsyncSession) -> bool:
    """Check if user is admin of the company"""
    result = await db.execute(
        select(CompanyMember).where(
            CompanyMember.user_id == user_id,
            CompanyMember.company_id == company_id,
            CompanyMember.role.in_(['admin', 'manager']),
            CompanyMember.is_active == True
        )
    )
    return result.scalar_one_or_none() is not None


# ============== COMPANY REGISTRATION ==============

@router.post("/register")
async def register_company(
    data: CompanyRegister,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Register a new company (pending admin verification)"""
    
    # Check if company email already exists
    existing = await db.execute(
        select(Company).where(Company.email == data.email)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Company with this email already registered")
    
    # Check if user already belongs to a company
    existing_membership = await get_user_company(current_user.id, db)
    if existing_membership:
        raise HTTPException(status_code=400, detail="You already belong to a company")
    
    # Create company
    company = Company(
        name=data.name,
        email=data.email,
        phone=data.phone,
        website=data.website,
        description=data.description,
        industry=data.industry,
        size=data.size,
        address=data.address,
        parish=data.parish,
        status='pending'
    )
    db.add(company)
    await db.flush()
    
    # Add registering user as admin
    member = CompanyMember(
        company_id=company.id,
        user_id=current_user.id,
        role='admin'
    )
    db.add(member)
    
    await db.commit()
    await db.refresh(company)
    
    return {
        "success": True,
        "message": "Company registration submitted. Pending admin verification.",
        "company": {
            "id": company.id,
            "name": company.name,
            "status": company.status
        }
    }


@router.get("/my-company")
async def get_my_company(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's company"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        return {"company": None, "membership": None}
    
    company = membership.company
    
    return {
        "company": {
            "id": company.id,
            "name": company.name,
            "email": company.email,
            "phone": company.phone,
            "website": company.website,
            "logo_url": company.logo_url,
            "description": company.description,
            "industry": company.industry,
            "size": company.size,
            "address": company.address,
            "parish": company.parish,
            "status": company.status,
            "total_volunteer_hours": company.total_volunteer_hours,
            "total_requests_helped": company.total_requests_helped,
            "total_members": company.total_members,
            "created_at": company.created_at.isoformat() if company.created_at else None
        },
        "membership": {
            "role": membership.role,
            "volunteer_hours": membership.volunteer_hours,
            "requests_helped": membership.requests_helped,
            "joined_at": membership.joined_at.isoformat() if membership.joined_at else None
        }
    }


@router.put("/company")
async def update_company(
    data: CompanyUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update company details (admin only)"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    company = membership.company
    
    # Update fields
    for field, value in data.dict(exclude_unset=True).items():
        if value is not None:
            setattr(company, field, value)
    
    await db.commit()
    await db.refresh(company)
    
    return {"success": True, "message": "Company updated"}


# ============== EMPLOYEE INVITES ==============

@router.post("/invites")
async def create_invite(
    data: InviteCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create employee invite code"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if membership.company.status != 'verified':
        raise HTTPException(status_code=400, detail="Company must be verified to invite members")
    
    # Generate unique code
    code = generate_invite_code()
    while True:
        existing = await db.execute(select(CompanyInvite).where(CompanyInvite.code == code))
        if not existing.scalar_one_or_none():
            break
        code = generate_invite_code()
    
    # Calculate expiry
    expires_at = datetime.now(timezone.utc) + timedelta(days=data.expires_days)
    
    invite = CompanyInvite(
        company_id=membership.company_id,
        code=code,
        email=data.email,
        max_uses=data.max_uses,
        expires_at=expires_at,
        created_by=current_user.id
    )
    db.add(invite)
    await db.commit()
    await db.refresh(invite)
    
    return {
        "success": True,
        "invite": {
            "id": invite.id,
            "code": invite.code,
            "link": f"/corporate/join/{invite.code}",
            "email": invite.email,
            "max_uses": invite.max_uses,
            "expires_at": invite.expires_at.isoformat() if invite.expires_at else None
        }
    }


@router.get("/invites")
async def list_invites(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List company invites"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.execute(
        select(CompanyInvite)
        .where(CompanyInvite.company_id == membership.company_id)
        .order_by(CompanyInvite.created_at.desc())
    )
    invites = result.scalars().all()
    
    return {
        "invites": [
            {
                "id": inv.id,
                "code": inv.code,
                "email": inv.email,
                "max_uses": inv.max_uses,
                "uses": inv.uses,
                "expires_at": inv.expires_at.isoformat() if inv.expires_at else None,
                "is_expired": inv.expires_at < datetime.now(timezone.utc) if inv.expires_at else False,
                "created_at": inv.created_at.isoformat() if inv.created_at else None
            }
            for inv in invites
        ]
    }


@router.delete("/invites/{invite_id}")
async def delete_invite(
    invite_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an invite"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.execute(
        select(CompanyInvite).where(
            CompanyInvite.id == invite_id,
            CompanyInvite.company_id == membership.company_id
        )
    )
    invite = result.scalar_one_or_none()
    
    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found")
    
    await db.delete(invite)
    await db.commit()
    
    return {"success": True}


@router.post("/join/{code}")
async def join_company(
    code: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Join company using invite code"""
    
    # Check if user already belongs to a company
    existing_membership = await get_user_company(current_user.id, db)
    if existing_membership:
        raise HTTPException(status_code=400, detail="You already belong to a company")
    
    # Find invite
    result = await db.execute(
        select(CompanyInvite)
        .where(CompanyInvite.code == code.upper())
        .options(selectinload(CompanyInvite.company))
    )
    invite = result.scalar_one_or_none()
    
    if not invite:
        raise HTTPException(status_code=404, detail="Invalid invite code")
    
    # Check expiry
    if invite.expires_at and invite.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invite code has expired")
    
    # Check max uses
    if invite.max_uses > 0 and invite.uses >= invite.max_uses:
        raise HTTPException(status_code=400, detail="Invite code has reached maximum uses")
    
    # Check email restriction
    if invite.email and invite.email.lower() != current_user.email.lower():
        raise HTTPException(status_code=400, detail="This invite is for a different email address")
    
    # Check company status
    if invite.company.status != 'verified':
        raise HTTPException(status_code=400, detail="Company is not verified yet")
    
    # Create membership
    member = CompanyMember(
        company_id=invite.company_id,
        user_id=current_user.id,
        role='member'
    )
    db.add(member)
    
    # Increment invite uses
    invite.uses += 1
    
    # Update company member count
    invite.company.total_members += 1
    
    await db.commit()
    
    return {
        "success": True,
        "message": f"Welcome to {invite.company.name}!",
        "company": {
            "id": invite.company.id,
            "name": invite.company.name
        }
    }


# ============== MEMBER MANAGEMENT ==============

@router.get("/members")
async def list_members(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List company members"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        raise HTTPException(status_code=404, detail="You don't belong to a company")
    
    result = await db.execute(
        select(CompanyMember)
        .where(CompanyMember.company_id == membership.company_id)
        .options(selectinload(CompanyMember.user))
        .order_by(CompanyMember.joined_at)
    )
    members = result.scalars().all()
    
    return {
        "members": [
            {
                "id": m.id,
                "user_id": m.user_id,
                "name": m.user.name if m.user else "Unknown",
                "email": m.user.email if m.user else None,
                "avatar_url": m.user.avatar_url if m.user else None,
                "role": m.role,
                "volunteer_hours": m.volunteer_hours,
                "requests_helped": m.requests_helped,
                "is_active": m.is_active,
                "joined_at": m.joined_at.isoformat() if m.joined_at else None
            }
            for m in members
        ]
    }


@router.put("/members/{member_id}/role")
async def update_member_role(
    member_id: str,
    role: str = Query(..., regex="^(admin|manager|member)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update member role (admin only)"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role != 'admin':
        raise HTTPException(status_code=403, detail="Only admins can change roles")
    
    result = await db.execute(
        select(CompanyMember).where(
            CompanyMember.id == member_id,
            CompanyMember.company_id == membership.company_id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Can't change own role if last admin
    if member.user_id == current_user.id and role != 'admin':
        admin_count = await db.execute(
            select(func.count(CompanyMember.id)).where(
                CompanyMember.company_id == membership.company_id,
                CompanyMember.role == 'admin',
                CompanyMember.is_active == True
            )
        )
        if admin_count.scalar() <= 1:
            raise HTTPException(status_code=400, detail="Cannot remove last admin")
    
    member.role = role
    await db.commit()
    
    return {"success": True, "message": f"Member role updated to {role}"}


@router.delete("/members/{member_id}")
async def remove_member(
    member_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove member from company"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.execute(
        select(CompanyMember).where(
            CompanyMember.id == member_id,
            CompanyMember.company_id == membership.company_id
        )
    )
    member = result.scalar_one_or_none()
    
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Can't remove self if admin
    if member.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot remove yourself")
    
    # Can't remove admins if you're a manager
    if member.role == 'admin' and membership.role != 'admin':
        raise HTTPException(status_code=403, detail="Managers cannot remove admins")
    
    member.is_active = False
    membership.company.total_members -= 1
    
    await db.commit()
    
    return {"success": True}


# ============== TEAM EVENTS ==============

@router.post("/events")
async def create_event(
    data: TeamEventCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create team volunteer event"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if membership.company.status != 'verified':
        raise HTTPException(status_code=400, detail="Company must be verified to create events")
    
    event = TeamEvent(
        company_id=membership.company_id,
        title=data.title,
        description=data.description,
        event_date=data.event_date,
        duration_hours=data.duration_hours,
        location=data.location,
        parish=data.parish,
        max_participants=data.max_participants,
        category=data.category,
        created_by=current_user.id
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    
    return {
        "success": True,
        "event": {
            "id": event.id,
            "title": event.title
        }
    }


@router.get("/events")
async def list_events(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List company events"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        raise HTTPException(status_code=404, detail="You don't belong to a company")
    
    query = select(TeamEvent).where(TeamEvent.company_id == membership.company_id)
    
    if status:
        query = query.where(TeamEvent.status == status)
    
    query = query.order_by(TeamEvent.event_date.desc())
    
    result = await db.execute(query.options(selectinload(TeamEvent.participants)))
    events = result.scalars().all()
    
    return {
        "events": [
            {
                "id": e.id,
                "title": e.title,
                "description": e.description,
                "event_date": e.event_date.isoformat() if e.event_date else None,
                "duration_hours": e.duration_hours,
                "location": e.location,
                "parish": e.parish,
                "max_participants": e.max_participants,
                "participant_count": len(e.participants),
                "category": e.category,
                "status": e.status,
                "created_at": e.created_at.isoformat() if e.created_at else None
            }
            for e in events
        ]
    }


@router.get("/events/{event_id}")
async def get_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get event details"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        raise HTTPException(status_code=404, detail="You don't belong to a company")
    
    result = await db.execute(
        select(TeamEvent)
        .where(TeamEvent.id == event_id, TeamEvent.company_id == membership.company_id)
        .options(selectinload(TeamEvent.participants).selectinload(TeamEventParticipant.user))
    )
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Check if current user is registered
    user_participant = next((p for p in event.participants if p.user_id == current_user.id), None)
    
    return {
        "event": {
            "id": event.id,
            "title": event.title,
            "description": event.description,
            "event_date": event.event_date.isoformat() if event.event_date else None,
            "duration_hours": event.duration_hours,
            "location": event.location,
            "parish": event.parish,
            "max_participants": event.max_participants,
            "category": event.category,
            "status": event.status,
            "created_at": event.created_at.isoformat() if event.created_at else None
        },
        "participants": [
            {
                "id": p.id,
                "user_id": p.user_id,
                "name": p.user.name if p.user else "Unknown",
                "status": p.status,
                "hours_logged": p.hours_logged
            }
            for p in event.participants
        ],
        "is_registered": user_participant is not None,
        "my_status": user_participant.status if user_participant else None
    }


@router.post("/events/{event_id}/register")
async def register_for_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Register for team event"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        raise HTTPException(status_code=404, detail="You don't belong to a company")
    
    result = await db.execute(
        select(TeamEvent)
        .where(TeamEvent.id == event_id, TeamEvent.company_id == membership.company_id)
        .options(selectinload(TeamEvent.participants))
    )
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if event.status != 'upcoming':
        raise HTTPException(status_code=400, detail="Cannot register for this event")
    
    # Check if already registered
    existing = next((p for p in event.participants if p.user_id == current_user.id), None)
    if existing:
        raise HTTPException(status_code=400, detail="Already registered")
    
    # Check max participants
    if event.max_participants > 0 and len(event.participants) >= event.max_participants:
        raise HTTPException(status_code=400, detail="Event is full")
    
    participant = TeamEventParticipant(
        event_id=event_id,
        user_id=current_user.id
    )
    db.add(participant)
    await db.commit()
    
    return {"success": True, "message": "Registered for event"}


@router.delete("/events/{event_id}/register")
async def unregister_from_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Unregister from team event"""
    result = await db.execute(
        select(TeamEventParticipant).where(
            TeamEventParticipant.event_id == event_id,
            TeamEventParticipant.user_id == current_user.id
        )
    )
    participant = result.scalar_one_or_none()
    
    if not participant:
        raise HTTPException(status_code=404, detail="Not registered for this event")
    
    await db.delete(participant)
    await db.commit()
    
    return {"success": True}


# ============== DASHBOARD & REPORTS ==============

@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get corporate dashboard data"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership:
        raise HTTPException(status_code=404, detail="You don't belong to a company")
    
    company = membership.company
    
    # Get member stats
    members_result = await db.execute(
        select(CompanyMember)
        .where(CompanyMember.company_id == company.id, CompanyMember.is_active == True)
        .options(selectinload(CompanyMember.user))
    )
    members = members_result.scalars().all()
    
    # Get upcoming events
    events_result = await db.execute(
        select(TeamEvent)
        .where(
            TeamEvent.company_id == company.id,
            TeamEvent.status == 'upcoming',
            TeamEvent.event_date >= datetime.now(timezone.utc)
        )
        .order_by(TeamEvent.event_date)
        .limit(5)
    )
    upcoming_events = events_result.scalars().all()
    
    # Top volunteers
    top_volunteers = sorted(members, key=lambda m: m.volunteer_hours, reverse=True)[:5]
    
    return {
        "company": {
            "id": company.id,
            "name": company.name,
            "logo_url": company.logo_url,
            "status": company.status,
            "total_volunteer_hours": company.total_volunteer_hours,
            "total_requests_helped": company.total_requests_helped,
            "total_members": len(members)
        },
        "stats": {
            "active_members": len([m for m in members if m.is_active]),
            "total_hours_this_month": sum(m.volunteer_hours for m in members),  # Simplified
            "upcoming_events": len(upcoming_events)
        },
        "upcoming_events": [
            {
                "id": e.id,
                "title": e.title,
                "event_date": e.event_date.isoformat() if e.event_date else None,
                "location": e.location
            }
            for e in upcoming_events
        ],
        "top_volunteers": [
            {
                "user_id": m.user_id,
                "name": m.user.name if m.user else "Unknown",
                "avatar_url": m.user.avatar_url if m.user else None,
                "volunteer_hours": m.volunteer_hours,
                "requests_helped": m.requests_helped
            }
            for m in top_volunteers
        ]
    }


@router.get("/reports/csr")
async def get_csr_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    format: str = Query("json", regex="^(json|csv)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate CSR (Corporate Social Responsibility) report"""
    membership = await get_user_company(current_user.id, db)
    
    if not membership or membership.role not in ['admin', 'manager']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    company = membership.company
    
    # Get all members with stats
    members_result = await db.execute(
        select(CompanyMember)
        .where(CompanyMember.company_id == company.id)
        .options(selectinload(CompanyMember.user))
    )
    members = members_result.scalars().all()
    
    # Get all completed events
    events_result = await db.execute(
        select(TeamEvent)
        .where(TeamEvent.company_id == company.id, TeamEvent.status == 'completed')
        .options(selectinload(TeamEvent.participants))
    )
    events = events_result.scalars().all()
    
    report_data = {
        "company": {
            "name": company.name,
            "industry": company.industry,
            "size": company.size
        },
        "report_period": {
            "start": start_date or "All time",
            "end": end_date or datetime.now(timezone.utc).isoformat()
        },
        "summary": {
            "total_members": len(members),
            "active_members": len([m for m in members if m.is_active]),
            "total_volunteer_hours": sum(m.volunteer_hours for m in members),
            "total_requests_helped": sum(m.requests_helped for m in members),
            "total_events_completed": len(events),
            "total_event_participants": sum(len(e.participants) for e in events)
        },
        "top_contributors": [
            {
                "name": m.user.name if m.user else "Unknown",
                "hours": m.volunteer_hours,
                "requests": m.requests_helped
            }
            for m in sorted(members, key=lambda x: x.volunteer_hours, reverse=True)[:10]
        ],
        "events_summary": [
            {
                "title": e.title,
                "date": e.event_date.isoformat() if e.event_date else None,
                "participants": len(e.participants),
                "category": e.category
            }
            for e in events
        ],
        "generated_at": datetime.now(timezone.utc).isoformat()
    }
    
    if format == "csv":
        # Return CSV format
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        writer.writerow(["CSR Report - " + company.name])
        writer.writerow([])
        writer.writerow(["Summary"])
        writer.writerow(["Total Members", report_data["summary"]["total_members"]])
        writer.writerow(["Total Volunteer Hours", report_data["summary"]["total_volunteer_hours"]])
        writer.writerow(["Total Requests Helped", report_data["summary"]["total_requests_helped"]])
        writer.writerow(["Total Events Completed", report_data["summary"]["total_events_completed"]])
        writer.writerow([])
        writer.writerow(["Top Contributors"])
        writer.writerow(["Name", "Hours", "Requests Helped"])
        for contrib in report_data["top_contributors"]:
            writer.writerow([contrib["name"], contrib["hours"], contrib["requests"]])
        
        from fastapi.responses import StreamingResponse
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=csr_report_{company.name}.csv"}
        )
    
    return report_data


# ============== LEADERBOARD ==============

@router.get("/leaderboard")
async def get_company_leaderboard(
    db: AsyncSession = Depends(get_db)
):
    """Get company leaderboard (public)"""
    result = await db.execute(
        select(Company)
        .where(Company.status == 'verified')
        .order_by(Company.total_volunteer_hours.desc())
        .limit(20)
    )
    companies = result.scalars().all()
    
    return {
        "leaderboard": [
            {
                "rank": idx + 1,
                "id": c.id,
                "name": c.name,
                "logo_url": c.logo_url,
                "industry": c.industry,
                "total_volunteer_hours": c.total_volunteer_hours,
                "total_requests_helped": c.total_requests_helped,
                "total_members": c.total_members
            }
            for idx, c in enumerate(companies)
        ]
    }


# ============== PRICING PLANS ==============

@router.get("/plans")
async def get_corporate_plans(
    db: AsyncSession = Depends(get_db)
):
    """Get available corporate plans"""
    result = await db.execute(
        select(CorporatePlan)
        .where(CorporatePlan.is_active == True)
        .order_by(CorporatePlan.sort_order)
    )
    plans = result.scalars().all()
    
    return {
        "plans": [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price_monthly": p.price_monthly,
                "price_yearly": p.price_yearly,
                "currency": p.currency,
                "max_members": p.max_members,
                "max_events_per_month": p.max_events_per_month,
                "features": json.loads(p.features) if p.features else [],
                "has_csr_reports": p.has_csr_reports,
                "has_custom_branding": p.has_custom_branding,
                "has_api_access": p.has_api_access,
                "has_dedicated_support": p.has_dedicated_support
            }
            for p in plans
        ]
    }



# ============== ADMIN: UPDATE PLANS ==============

class PlanUpdate(BaseModel):
    price_monthly: Optional[float] = None
    price_yearly: Optional[float] = None
    currency: Optional[str] = None
    max_members: Optional[int] = None
    max_events_per_month: Optional[int] = None
    features: Optional[List[str]] = None

@router.put("/plans/{plan_id}")
async def update_corporate_plan(
    plan_id: str,
    data: PlanUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a corporate plan (Admin only)"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(
        select(CorporatePlan).where(CorporatePlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # Update fields
    if data.price_monthly is not None:
        plan.price_monthly = data.price_monthly
    if data.price_yearly is not None:
        plan.price_yearly = data.price_yearly
    if data.currency is not None:
        plan.currency = data.currency
    if data.max_members is not None:
        plan.max_members = data.max_members
    if data.max_events_per_month is not None:
        plan.max_events_per_month = data.max_events_per_month
    if data.features is not None:
        plan.features = json.dumps(data.features)
    
    await db.commit()
    
    return {"success": True, "message": f"Plan {plan.name} updated"}


@router.post("/plans/update-all-currency")
async def update_all_plans_currency(
    currency: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update currency for all plans (Admin only)"""
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    result = await db.execute(select(CorporatePlan))
    plans = result.scalars().all()
    
    for plan in plans:
        plan.currency = currency
    
    await db.commit()
    
    return {"success": True, "message": f"All plans updated to {currency}", "plans_updated": len(plans)}
