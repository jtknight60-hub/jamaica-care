"""
Admin routes - user management, analytics, background check approval
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database import get_db
from models import User, Request as HelpRequest, Offer, Donation, Subscription, BackgroundCheck
from utils import get_current_user

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def require_admin(user: User) -> User:
    """Check if user is admin"""
    if user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


# ============== MANUAL USER VERIFICATION ==============

@router.post("/verify-user")
async def admin_verify_user(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Manually verify a user who completed training but verification failed.
    Admin only endpoint.
    
    Body: {"email": "user@example.com"} or {"user_id": "uuid"}
    """
    require_admin(current_user)
    
    email = data.get("email")
    user_id = data.get("user_id")
    
    if not email and not user_id:
        raise HTTPException(status_code=400, detail="Provide either 'email' or 'user_id'")
    
    # Find the user
    if email:
        result = await db.execute(select(User).where(User.email == email))
    else:
        result = await db.execute(select(User).where(User.id == user_id))
    
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.is_verified and user.training_completed:
        return {
            "success": True,
            "message": f"User {user.name} ({user.email}) is already verified",
            "user_id": user.id,
            "was_already_verified": True
        }
    
    # Generate certificate
    import uuid
    from certificate_service import generate_certificate_pdf, send_certificate_email
    
    certificate_id = f"JC-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
    
    # Update user verification status
    user.is_verified = True
    user.training_completed = True
    user.training_completed_at = datetime.utcnow()
    
    # Try to send certificate
    try:
        pdf_bytes = generate_certificate_pdf(
            volunteer_name=user.name,
            completion_date=datetime.utcnow(),
            certificate_id=certificate_id
        )
        
        email_sent = await send_certificate_email(
            recipient_email=user.email,
            recipient_name=user.name,
            certificate_pdf=pdf_bytes,
            certificate_id=certificate_id
        )
        
        if email_sent:
            user.certificate_sent = True
    except Exception as e:
        # Log but don't fail - user is still verified
        import logging
        logging.error(f"Certificate generation failed for {user.email}: {e}")
    
    await db.commit()
    
    return {
        "success": True,
        "message": f"User {user.name} ({user.email}) has been verified",
        "user_id": user.id,
        "certificate_id": certificate_id,
        "certificate_sent": user.certificate_sent,
        "verified_at": user.training_completed_at.isoformat() if user.training_completed_at else None
    }


@router.post("/bulk-verify-users")
async def admin_bulk_verify_users(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Bulk verify multiple users by email list.
    Admin only endpoint.
    
    Body: {"emails": ["user1@example.com", "user2@example.com"]}
    """
    require_admin(current_user)
    
    emails = data.get("emails", [])
    
    if not emails:
        raise HTTPException(status_code=400, detail="Provide list of emails")
    
    results = []
    
    for email in emails:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        
        if not user:
            results.append({"email": email, "status": "not_found"})
            continue
        
        if user.is_verified and user.training_completed:
            results.append({"email": email, "status": "already_verified", "user_id": user.id})
            continue
        
        # Verify user
        user.is_verified = True
        user.training_completed = True
        user.training_completed_at = datetime.utcnow()
        
        results.append({"email": email, "status": "verified", "user_id": user.id})
    
    await db.commit()
    
    return {
        "success": True,
        "total_processed": len(emails),
        "results": results
    }


@router.get("/unverified-volunteers")
async def admin_get_unverified_volunteers(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of volunteers who are not yet verified.
    Useful to find users affected by the verification bug.
    """
    require_admin(current_user)
    
    result = await db.execute(
        select(User)
        .where(User.role == 'volunteer')
        .where((User.is_verified == False) | (User.is_verified == None))
        .order_by(User.created_at.desc())
    )
    users = result.scalars().all()
    
    return {
        "count": len(users),
        "unverified_volunteers": [
            {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "parish": u.parish,
                "training_completed": u.training_completed,
                "created_at": u.created_at.isoformat() if u.created_at else None
            }
            for u in users
        ]
    }


@router.get("/users")
async def get_all_users(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all users (admin only)"""
    require_admin(current_user)
    
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active if u.is_active is not None else True,
            "is_verified": u.is_verified,
            "parish": u.parish,
            "created_at": u.created_at.isoformat() if u.created_at else None
        }
        for u in users
    ]


@router.get("/requests")
async def get_all_requests(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all help requests (admin only)"""
    require_admin(current_user)
    
    result = await db.execute(
        select(HelpRequest)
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
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "User": {"name": r.user.name if r.user else "Unknown"}
        }
        for r in requests
    ]


@router.get("/offers")
async def get_all_offers(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all offers (admin only)"""
    require_admin(current_user)
    
    result = await db.execute(
        select(Offer)
        .options(
            selectinload(Offer.user),
            selectinload(Offer.request).selectinload(HelpRequest.user)
        )
        .order_by(Offer.created_at.desc())
    )
    offers = result.scalars().all()
    
    return [
        {
            "id": o.id,
            "message": o.message,
            "status": o.status,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "User": {"name": o.user.name if o.user else "Unknown"},
            "Request": {
                "User": {"name": o.request.user.name if o.request and o.request.user else "Unknown"}
            } if o.request else None
        }
        for o in offers
    ]


@router.get("/analytics")
async def admin_get_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get platform analytics (admin only) - returns structured data for dashboard"""
    require_admin(current_user)
    
    # Use naive datetime to match database storage
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    # === USERS ANALYTICS ===
    total_users = (await db.execute(select(func.count(User.id)))).scalar() or 0
    new_users_30d = (await db.execute(
        select(func.count(User.id)).where(User.created_at >= thirty_days_ago)
    )).scalar() or 0
    
    # By role
    users_by_role = {}
    for role in ['user', 'volunteer', 'admin']:
        count = (await db.execute(
            select(func.count(User.id)).where(User.role == role)
        )).scalar() or 0
        users_by_role[role] = count
    
    # === REQUESTS ANALYTICS ===
    total_requests = (await db.execute(select(func.count(HelpRequest.id)))).scalar() or 0
    
    # By status - use only valid enum values
    requests_by_status = {}
    for status in ['pending', 'accepted', 'completed', 'cancelled']:
        count = (await db.execute(
            select(func.count(HelpRequest.id)).where(HelpRequest.status == status)
        )).scalar() or 0
        requests_by_status[status] = count
    
    # By parish
    requests_by_parish = {}
    try:
        parish_result = await db.execute(
            select(HelpRequest.parish, func.count(HelpRequest.id))
            .where(HelpRequest.parish.isnot(None))
            .group_by(HelpRequest.parish)
        )
        for parish, count in parish_result.fetchall():
            if parish:
                requests_by_parish[parish] = count
    except Exception:
        pass  # Parish grouping is optional
    
    # === OFFERS ANALYTICS ===
    total_offers = (await db.execute(select(func.count(Offer.id)))).scalar() or 0
    
    offers_by_status = {}
    for status in ['pending', 'accepted', 'rejected', 'completed']:
        count = (await db.execute(
            select(func.count(Offer.id)).where(Offer.status == status)
        )).scalar() or 0
        offers_by_status[status] = count
    
    # === REVENUE ANALYTICS ===
    try:
        total_donations = (await db.execute(
            select(func.sum(Donation.amount)).where(Donation.status == 'completed')
        )).scalar() or 0
        
        donations_30d = (await db.execute(
            select(func.sum(Donation.amount)).where(
                Donation.status == 'completed',
                Donation.created_at >= thirty_days_ago
            )
        )).scalar() or 0
    except Exception:
        total_donations = 0
        donations_30d = 0
    
    try:
        active_subs = (await db.execute(
            select(func.count(Subscription.id)).where(Subscription.status == 'active')
        )).scalar() or 0
    except Exception:
        active_subs = 0
    
    # Revenue by type (simplified)
    revenue_by_type = {
        "donation": float(total_donations),
        "premium_monthly": 0,
        "premium_yearly": 0,
        "featured_request": 0
    }
    
    # Recent transactions
    recent_transactions = []
    try:
        recent_donations = await db.execute(
            select(Donation)
            .order_by(Donation.created_at.desc())
            .limit(10)
        )
        recent_transactions = [
            {
                "id": d.id,
                "amount": float(d.amount) if d.amount else 0,
                "payment_type": "donation",
                "status": d.status,
                "created_at": d.created_at.isoformat() if d.created_at else None
            }
            for d in recent_donations.scalars().all()
        ]
    except Exception:
        pass
    
    return {
        "users": {
            "total": total_users,
            "new_last_30_days": new_users_30d,
            "by_role": users_by_role
        },
        "requests": {
            "total": total_requests,
            "by_status": requests_by_status,
            "by_parish": requests_by_parish
        },
        "offers": {
            "total": total_offers,
            "by_status": offers_by_status
        },
        "revenue": {
            "total": float(total_donations),
            "last_30_days": float(donations_30d),
            "by_type": revenue_by_type,
            "active_subscriptions": active_subs
        },
        "recent_transactions": recent_transactions,
        # Legacy flat format for backward compatibility
        "total_users": total_users,
        "total_volunteers": users_by_role.get('volunteer', 0),
        "total_regular_users": users_by_role.get('user', 0),
        "total_requests": total_requests,
        "total_offers": total_offers,
        "pending_requests": requests_by_status.get('pending', 0),
        "completed_requests": requests_by_status.get('completed', 0),
        "new_users_30d": new_users_30d,
        "total_donations": float(total_donations),
        "active_subscriptions": active_subs,
        "completion_rate": round((requests_by_status.get('completed', 0) / total_requests * 100) if total_requests > 0 else 0, 1)
    }


@router.put("/users/{user_id}/toggle")
async def toggle_user_status(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Toggle user active status (activate/deactivate)"""
    require_admin(current_user)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Toggle the status
    current_status = user.is_active if user.is_active is not None else True
    user.is_active = not current_status
    await db.commit()
    
    return {"success": True, "is_active": user.is_active}


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: str,
    is_active: bool = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Activate or deactivate a user"""
    require_admin(current_user)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = is_active
    await db.commit()
    
    return {"success": True, "is_active": is_active}


@router.put("/requests/{request_id}")
async def update_request_status(
    request_id: str,
    status: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a help request status (admin only)"""
    require_admin(current_user)
    
    valid_statuses = ['pending', 'accepted', 'in_progress', 'completed', 'cancelled']
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    result = await db.execute(select(HelpRequest).where(HelpRequest.id == request_id))
    request = result.scalar_one_or_none()
    
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    request.status = status
    await db.commit()
    
    return {"success": True, "status": status}


@router.put("/offers/{offer_id}")
async def update_offer_status(
    offer_id: str,
    status: str = Query(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update an offer status (admin only)"""
    require_admin(current_user)
    
    valid_statuses = ['pending', 'accepted', 'rejected', 'completed']
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    result = await db.execute(select(Offer).where(Offer.id == offer_id))
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    offer.status = status
    await db.commit()
    
    return {"success": True, "status": status}


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: str,
    role: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a user's role"""
    require_admin(current_user)
    
    if role not in ['user', 'volunteer', 'admin']:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.role = role
    await db.commit()
    
    return {"success": True, "role": role}


@router.put("/users/{user_id}/verify")
async def verify_volunteer(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Verify a volunteer"""
    require_admin(current_user)
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_verified = True
    await db.commit()
    
    return {"success": True}


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a user and all related records"""
    require_admin(current_user)
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Manually delete related records that may have FK constraints
    from models import EmailVerification, BackgroundCheck, VolunteerLocation, VolunteerStats, VolunteerAvailability, Notification
    from sqlalchemy import delete
    
    # Delete related records
    await db.execute(delete(EmailVerification).where(EmailVerification.user_id == user_id))
    await db.execute(delete(BackgroundCheck).where(BackgroundCheck.user_id == user_id))
    await db.execute(delete(VolunteerLocation).where(VolunteerLocation.user_id == user_id))
    await db.execute(delete(VolunteerStats).where(VolunteerStats.user_id == user_id))
    await db.execute(delete(VolunteerAvailability).where(VolunteerAvailability.user_id == user_id))
    await db.execute(delete(Notification).where(Notification.user_id == user_id))
    
    # Now delete the user (cascades should handle the rest)
    await db.delete(user)
    await db.commit()
    
    return {"success": True}


# ============== BACKGROUND CHECKS ==============

@router.get("/background-checks")
async def get_all_background_checks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all background check applications"""
    require_admin(current_user)
    
    result = await db.execute(
        select(BackgroundCheck).order_by(BackgroundCheck.submitted_at.desc())
    )
    checks = result.scalars().all()
    
    check_list = []
    for check in checks:
        user_result = await db.execute(select(User).where(User.id == check.user_id))
        user = user_result.scalar_one_or_none()
        check_list.append({
            "id": check.id,
            "user_id": check.user_id,
            "user_name": user.name if user else "Unknown",
            "user_email": user.email if user else None,
            "status": check.status,
            "government_id_uploaded": check.government_id_uploaded,
            "police_record_uploaded": check.police_record_uploaded,
            "submitted_at": check.submitted_at.isoformat() if check.submitted_at else None
        })
    
    return {"background_checks": check_list}


@router.put("/background-checks/{check_id}")
async def update_background_check(
    check_id: str,
    status: str,
    admin_notes: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Approve or reject a background check"""
    require_admin(current_user)
    
    result = await db.execute(select(BackgroundCheck).where(BackgroundCheck.id == check_id))
    check = result.scalar_one_or_none()
    
    if not check:
        raise HTTPException(status_code=404, detail="Background check not found")
    
    check.status = status
    check.admin_notes = admin_notes
    if status in ['approved', 'rejected']:
        check.completed_at = datetime.utcnow()
    
    # If approved, mark volunteer as verified
    if status == 'approved':
        user_result = await db.execute(select(User).where(User.id == check.user_id))
        user = user_result.scalar_one_or_none()
        if user:
            user.is_verified = True
    
    await db.commit()
    
    return {"success": True, "status": check.status}


# ============== COMPANY VERIFICATION (ADMIN) ==============

@router.get("/companies")
async def get_all_companies(
    status: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all companies (admin only)"""
    require_admin(current_user)
    
    from models_corporate import Company
    
    query = select(Company).order_by(Company.created_at.desc())
    if status:
        query = query.where(Company.status == status)
    
    result = await db.execute(query)
    companies = result.scalars().all()
    
    return [
        {
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "website": c.website,
            "industry": c.industry,
            "size": c.size,
            "parish": c.parish,
            "status": c.status,
            "total_members": c.total_members,
            "total_volunteer_hours": c.total_volunteer_hours,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "verified_at": c.verified_at.isoformat() if c.verified_at else None
        }
        for c in companies
    ]


@router.put("/companies/{company_id}/verify")
async def verify_company(
    company_id: str,
    action: str,  # 'approve' or 'reject'
    reason: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Verify or reject a company (admin only)"""
    require_admin(current_user)
    
    from models_corporate import Company
    from datetime import datetime, timezone
    
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    if action == 'approve':
        company.status = 'verified'
        company.verified_at = datetime.now(timezone.utc)
        company.verified_by = current_user.id
        company.rejection_reason = None
        message = f"Company '{company.name}' has been verified"
    elif action == 'reject':
        company.status = 'rejected'
        company.rejection_reason = reason
        message = f"Company '{company.name}' has been rejected"
    else:
        raise HTTPException(status_code=400, detail="Invalid action. Use 'approve' or 'reject'")
    
    await db.commit()
    
    return {"success": True, "message": message, "status": company.status}


@router.put("/companies/{company_id}/suspend")
async def suspend_company(
    company_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Suspend a company (admin only)"""
    require_admin(current_user)
    
    from models_corporate import Company
    
    result = await db.execute(select(Company).where(Company.id == company_id))
    company = result.scalar_one_or_none()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    company.status = 'suspended'
    await db.commit()
    
    return {"success": True, "message": f"Company '{company.name}' has been suspended"}


@router.post("/send-weekly-reports")
async def trigger_weekly_reports(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Manually trigger weekly reports (admin only)"""
    require_admin(current_user)
    
    from weekly_reports import send_weekly_reports
    result = await send_weekly_reports()
    
    return {
        "success": True,
        "message": f"Weekly reports sent to {result['sent']} out of {result['total']} volunteers"
    }
