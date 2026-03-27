"""
Admin routes - user management, analytics, background check approval
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Request as HelpRequest, Offer, Donation, Subscription, BackgroundCheck
from utils import get_current_user

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def require_admin(user: User) -> User:
    """Check if user is admin"""
    if user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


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
            "is_active": u.is_active,
            "is_verified": u.is_verified,
            "parish": u.parish,
            "created_at": u.created_at.isoformat() if u.created_at else None
        }
        for u in users
    ]


@router.get("/analytics")
async def admin_get_analytics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get platform analytics (admin only)"""
    require_admin(current_user)
    
    # Total counts
    users_count = await db.execute(select(func.count(User.id)))
    total_users = users_count.scalar()
    
    requests_count = await db.execute(select(func.count(HelpRequest.id)))
    total_requests = requests_count.scalar()
    
    offers_count = await db.execute(select(func.count(Offer.id)))
    total_offers = offers_count.scalar()
    
    # Role breakdown
    volunteers_count = await db.execute(select(func.count(User.id)).where(User.role == 'volunteer'))
    total_volunteers = volunteers_count.scalar()
    
    regular_users_count = await db.execute(select(func.count(User.id)).where(User.role == 'user'))
    total_regular_users = regular_users_count.scalar()
    
    # Request status breakdown
    pending_count = await db.execute(select(func.count(HelpRequest.id)).where(HelpRequest.status == 'pending'))
    completed_count = await db.execute(select(func.count(HelpRequest.id)).where(HelpRequest.status == 'completed'))
    
    # Recent activity (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    new_users = await db.execute(
        select(func.count(User.id)).where(User.created_at >= thirty_days_ago)
    )
    new_requests = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.created_at >= thirty_days_ago)
    )
    
    # Donation stats
    donations_sum = await db.execute(
        select(func.sum(Donation.amount)).where(Donation.status == 'completed')
    )
    total_donations = donations_sum.scalar() or 0
    
    # Active subscriptions
    active_subs = await db.execute(
        select(func.count(Subscription.id)).where(Subscription.status == 'active')
    )
    
    return {
        "total_users": total_users,
        "total_volunteers": total_volunteers,
        "total_regular_users": total_regular_users,
        "total_requests": total_requests,
        "total_offers": total_offers,
        "pending_requests": pending_count.scalar(),
        "completed_requests": completed_count.scalar(),
        "new_users_30d": new_users.scalar(),
        "new_requests_30d": new_requests.scalar(),
        "total_donations": float(total_donations),
        "active_subscriptions": active_subs.scalar(),
        "completion_rate": round((completed_count.scalar() / total_requests * 100) if total_requests > 0 else 0, 1)
    }


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: str,
    is_active: bool,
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
    """Delete a user"""
    require_admin(current_user)
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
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
