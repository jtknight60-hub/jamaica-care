"""
Advanced Analytics API - Comprehensive platform statistics and insights
"""
import json
import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select, func, and_, or_, extract, text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from enum import Enum

from database import get_db
from models import (
    User, Request as HelpRequest, Offer, Donation, PaymentTransaction,
    VolunteerStats, ParishSponsor, BusinessBadge, JAMAICA_PARISHES
)
from utils import get_current_user

router = APIRouter(prefix="/api/admin/analytics", tags=["Advanced Analytics"])
logger = logging.getLogger(__name__)


class TimePeriod(str, Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    ALL = "all"


def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def get_period_start(period: TimePeriod) -> datetime:
    """Get the start datetime for a given period"""
    now = datetime.utcnow()
    if period == TimePeriod.DAY:
        return now - timedelta(days=1)
    elif period == TimePeriod.WEEK:
        return now - timedelta(weeks=1)
    elif period == TimePeriod.MONTH:
        return now - timedelta(days=30)
    elif period == TimePeriod.QUARTER:
        return now - timedelta(days=90)
    elif period == TimePeriod.YEAR:
        return now - timedelta(days=365)
    else:
        return datetime(2020, 1, 1)  # All time


# ============== OVERVIEW DASHBOARD ==============
@router.get("/overview")
async def get_analytics_overview(
    period: TimePeriod = Query(TimePeriod.MONTH),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive analytics overview"""
    
    period_start = get_period_start(period)
    
    # User Statistics
    total_users_result = await db.execute(select(func.count(User.id)))
    total_users = total_users_result.scalar() or 0
    
    new_users_result = await db.execute(
        select(func.count(User.id)).where(User.created_at >= period_start)
    )
    new_users = new_users_result.scalar() or 0
    
    volunteers_result = await db.execute(
        select(func.count(User.id)).where(User.role == 'volunteer')
    )
    total_volunteers = volunteers_result.scalar() or 0
    
    verified_volunteers_result = await db.execute(
        select(func.count(User.id)).where(
            and_(User.role == 'volunteer', User.is_verified == True)
        )
    )
    verified_volunteers = verified_volunteers_result.scalar() or 0
    
    # Request Statistics
    total_requests_result = await db.execute(select(func.count(HelpRequest.id)))
    total_requests = total_requests_result.scalar() or 0
    
    completed_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.status == 'completed')
    )
    completed_requests = completed_requests_result.scalar() or 0
    
    pending_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.status == 'pending')
    )
    pending_requests = pending_requests_result.scalar() or 0
    
    period_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.created_at >= period_start)
    )
    period_requests = period_requests_result.scalar() or 0
    
    # Donation Statistics
    total_donations_result = await db.execute(
        select(func.sum(Donation.amount)).where(Donation.status == 'completed')
    )
    total_donations = total_donations_result.scalar() or 0
    
    period_donations_result = await db.execute(
        select(func.sum(Donation.amount)).where(
            and_(Donation.status == 'completed', Donation.created_at >= period_start)
        )
    )
    period_donations = period_donations_result.scalar() or 0
    
    donation_count_result = await db.execute(
        select(func.count(Donation.id)).where(Donation.status == 'completed')
    )
    donation_count = donation_count_result.scalar() or 0
    
    # Sponsor Revenue
    sponsor_revenue_result = await db.execute(
        select(func.sum(ParishSponsor.amount)).where(ParishSponsor.status == 'active')
    )
    sponsor_revenue = sponsor_revenue_result.scalar() or 0
    
    # Badge Revenue (calculated)
    badge_prices = {'standard': 99, 'gold': 249, 'platinum': 499}
    badges_result = await db.execute(
        select(BusinessBadge).where(BusinessBadge.status == 'verified')
    )
    verified_badges = badges_result.scalars().all()
    badge_revenue = sum(badge_prices.get(b.badge_type, 99) for b in verified_badges)
    
    # Calculate completion rate
    completion_rate = (completed_requests / total_requests * 100) if total_requests > 0 else 0
    
    return {
        "period": period.value,
        "users": {
            "total": total_users,
            "new_in_period": new_users,
            "total_volunteers": total_volunteers,
            "verified_volunteers": verified_volunteers,
            "verification_rate": round(verified_volunteers / total_volunteers * 100, 1) if total_volunteers > 0 else 0
        },
        "requests": {
            "total": total_requests,
            "completed": completed_requests,
            "pending": pending_requests,
            "in_period": period_requests,
            "completion_rate": round(completion_rate, 1)
        },
        "revenue": {
            "total_donations": float(total_donations),
            "period_donations": float(period_donations),
            "donation_count": donation_count,
            "sponsor_revenue": float(sponsor_revenue),
            "badge_revenue": badge_revenue,
            "total_revenue": float(total_donations) + float(sponsor_revenue) + badge_revenue
        },
        "generated_at": datetime.utcnow().isoformat()
    }


# ============== REVENUE TRENDS ==============
@router.get("/revenue-trends")
async def get_revenue_trends(
    period: TimePeriod = Query(TimePeriod.MONTH),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get revenue trends over time"""
    
    period_start = get_period_start(period)
    
    # Get donations by date
    donations_result = await db.execute(
        select(Donation).where(
            and_(
                Donation.status == 'completed',
                Donation.created_at >= period_start
            )
        ).order_by(Donation.created_at)
    )
    donations = donations_result.scalars().all()
    
    # Group by day/week/month depending on period
    revenue_by_date = {}
    for d in donations:
        if period in [TimePeriod.DAY, TimePeriod.WEEK]:
            date_key = d.created_at.strftime("%Y-%m-%d")
        elif period == TimePeriod.MONTH:
            date_key = d.created_at.strftime("%Y-%m-%d")
        else:
            date_key = d.created_at.strftime("%Y-%m")
        
        if date_key not in revenue_by_date:
            revenue_by_date[date_key] = {"donations": 0, "count": 0}
        revenue_by_date[date_key]["donations"] += d.amount
        revenue_by_date[date_key]["count"] += 1
    
    # Convert to list sorted by date
    trends = [
        {"date": k, "revenue": v["donations"], "count": v["count"]}
        for k, v in sorted(revenue_by_date.items())
    ]
    
    return {
        "period": period.value,
        "trends": trends,
        "total_revenue": sum(t["revenue"] for t in trends),
        "total_transactions": sum(t["count"] for t in trends)
    }


# ============== USER GROWTH ==============
@router.get("/user-growth")
async def get_user_growth(
    period: TimePeriod = Query(TimePeriod.MONTH),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get user registration trends"""
    
    period_start = get_period_start(period)
    
    users_result = await db.execute(
        select(User).where(User.created_at >= period_start).order_by(User.created_at)
    )
    users = users_result.scalars().all()
    
    # Group by date
    growth_by_date = {}
    for u in users:
        if period in [TimePeriod.DAY, TimePeriod.WEEK]:
            date_key = u.created_at.strftime("%Y-%m-%d")
        elif period == TimePeriod.MONTH:
            date_key = u.created_at.strftime("%Y-%m-%d")
        else:
            date_key = u.created_at.strftime("%Y-%m")
        
        if date_key not in growth_by_date:
            growth_by_date[date_key] = {"users": 0, "volunteers": 0}
        growth_by_date[date_key]["users"] += 1
        if u.role == 'volunteer':
            growth_by_date[date_key]["volunteers"] += 1
    
    trends = [
        {"date": k, "new_users": v["users"], "new_volunteers": v["volunteers"]}
        for k, v in sorted(growth_by_date.items())
    ]
    
    # Calculate cumulative totals
    cumulative = 0
    for t in trends:
        cumulative += t["new_users"]
        t["cumulative_users"] = cumulative
    
    return {
        "period": period.value,
        "trends": trends,
        "total_new_users": sum(t["new_users"] for t in trends),
        "total_new_volunteers": sum(t["new_volunteers"] for t in trends)
    }


# ============== PARISH PERFORMANCE ==============
@router.get("/parish-performance")
async def get_parish_performance(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get performance metrics by parish"""
    
    parish_stats = []
    
    for parish_info in JAMAICA_PARISHES:
        parish_id = parish_info['id']
        parish_name = parish_info['name']
        
        # Users in parish
        users_result = await db.execute(
            select(func.count(User.id)).where(User.parish == parish_id)
        )
        user_count = users_result.scalar() or 0
        
        # Volunteers in parish
        volunteers_result = await db.execute(
            select(func.count(User.id)).where(
                and_(User.parish == parish_id, User.role == 'volunteer')
            )
        )
        volunteer_count = volunteers_result.scalar() or 0
        
        # Requests from parish
        requests_result = await db.execute(
            select(func.count(HelpRequest.id)).where(HelpRequest.parish == parish_id)
        )
        request_count = requests_result.scalar() or 0
        
        # Completed requests
        completed_result = await db.execute(
            select(func.count(HelpRequest.id)).where(
                and_(HelpRequest.parish == parish_id, HelpRequest.status == 'completed')
            )
        )
        completed_count = completed_result.scalar() or 0
        
        # Active sponsors
        sponsors_result = await db.execute(
            select(func.count(ParishSponsor.id)).where(
                and_(ParishSponsor.parish == parish_name, ParishSponsor.status == 'active')
            )
        )
        sponsor_count = sponsors_result.scalar() or 0
        
        completion_rate = (completed_count / request_count * 100) if request_count > 0 else 0
        
        parish_stats.append({
            "parish_id": parish_id,
            "parish_name": parish_name,
            "region": parish_info['region'],
            "total_users": user_count,
            "volunteers": volunteer_count,
            "requests": request_count,
            "completed": completed_count,
            "completion_rate": round(completion_rate, 1),
            "active_sponsors": sponsor_count
        })
    
    # Sort by total activity
    parish_stats.sort(key=lambda x: x["requests"] + x["volunteers"], reverse=True)
    
    return {
        "parishes": parish_stats,
        "top_parish": parish_stats[0] if parish_stats else None,
        "total_parishes": len(parish_stats)
    }


# ============== VOLUNTEER ACTIVITY ==============
@router.get("/volunteer-activity")
async def get_volunteer_activity(
    period: TimePeriod = Query(TimePeriod.MONTH),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get top volunteer activity"""
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats, User)
        .join(User, VolunteerStats.user_id == User.id)
        .order_by(VolunteerStats.total_points.desc())
        .limit(limit)
    )
    results = stats_result.all()
    
    volunteers = []
    for stats, user in results:
        volunteers.append({
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "parish": user.parish,
            "is_verified": user.is_verified,
            "total_points": stats.total_points,
            "requests_completed": stats.requests_completed,
            "current_streak": stats.current_streak,
            "level": stats.level,
            "badges": json.loads(stats.badges) if stats.badges else []
        })
    
    # Get total volunteer hours (estimated 2 hours per completion)
    total_hours = sum(v["requests_completed"] * 2 for v in volunteers)
    
    return {
        "top_volunteers": volunteers,
        "total_volunteers_listed": len(volunteers),
        "total_estimated_hours": total_hours,
        "total_points_earned": sum(v["total_points"] for v in volunteers)
    }


# ============== REQUEST CATEGORIES ==============
@router.get("/request-categories")
async def get_request_categories(
    period: TimePeriod = Query(TimePeriod.MONTH),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get request breakdown by category"""
    
    period_start = get_period_start(period)
    
    categories = ['medical', 'transport', 'shopping', 'companionship', 'household', 'financial', 'education', 'other']
    
    category_stats = []
    for category in categories:
        # Total in category
        total_result = await db.execute(
            select(func.count(HelpRequest.id)).where(
                and_(
                    HelpRequest.category == category,
                    HelpRequest.created_at >= period_start
                )
            )
        )
        total = total_result.scalar() or 0
        
        # Completed
        completed_result = await db.execute(
            select(func.count(HelpRequest.id)).where(
                and_(
                    HelpRequest.category == category,
                    HelpRequest.status == 'completed',
                    HelpRequest.created_at >= period_start
                )
            )
        )
        completed = completed_result.scalar() or 0
        
        category_stats.append({
            "category": category,
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "completion_rate": round(completed / total * 100, 1) if total > 0 else 0
        })
    
    # Sort by total
    category_stats.sort(key=lambda x: x["total"], reverse=True)
    
    return {
        "period": period.value,
        "categories": category_stats,
        "most_requested": category_stats[0]["category"] if category_stats else None
    }


# ============== EXPORT DATA ==============
@router.get("/export")
async def export_analytics(
    format: str = Query("json", enum=["json", "csv"]),
    period: TimePeriod = Query(TimePeriod.MONTH),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Export analytics data"""
    
    # Gather all data
    overview = await get_analytics_overview(period, current_user, db)
    revenue = await get_revenue_trends(period, current_user, db)
    growth = await get_user_growth(period, current_user, db)
    parishes = await get_parish_performance(current_user, db)
    categories = await get_request_categories(period, current_user, db)
    
    export_data = {
        "exported_at": datetime.utcnow().isoformat(),
        "period": period.value,
        "overview": overview,
        "revenue_trends": revenue,
        "user_growth": growth,
        "parish_performance": parishes,
        "request_categories": categories
    }
    
    if format == "csv":
        # Convert to CSV format
        import csv
        import io
        
        output = io.StringIO()
        
        # Overview section
        writer = csv.writer(output)
        writer.writerow(["Jamaica Care Analytics Export"])
        writer.writerow(["Period", period.value])
        writer.writerow(["Exported At", datetime.utcnow().isoformat()])
        writer.writerow([])
        
        # Users
        writer.writerow(["=== USER STATISTICS ==="])
        writer.writerow(["Total Users", overview["users"]["total"]])
        writer.writerow(["New Users (Period)", overview["users"]["new_in_period"]])
        writer.writerow(["Total Volunteers", overview["users"]["total_volunteers"]])
        writer.writerow(["Verified Volunteers", overview["users"]["verified_volunteers"]])
        writer.writerow([])
        
        # Revenue
        writer.writerow(["=== REVENUE ==="])
        writer.writerow(["Total Donations", f"${overview['revenue']['total_donations']:,.2f}"])
        writer.writerow(["Sponsor Revenue", f"${overview['revenue']['sponsor_revenue']:,.2f}"])
        writer.writerow(["Badge Revenue", f"${overview['revenue']['badge_revenue']:,.2f}"])
        writer.writerow(["Total Revenue", f"${overview['revenue']['total_revenue']:,.2f}"])
        
        return {
            "format": "csv",
            "data": output.getvalue()
        }
    
    return export_data


# ============== EMAIL REPORTS ==============
@router.post("/send-report")
async def send_analytics_report(
    report_type: str = Query("weekly", enum=["weekly", "monthly"]),
    email: Optional[str] = Query(None, description="Specific email to send to (test mode)"),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """Manually trigger an analytics report email"""
    from services.analytics_reports import send_test_report, send_weekly_report, send_monthly_report
    
    try:
        if email:
            # Test mode - send to specific email
            result = await send_test_report(email, report_type)
            return {
                "success": result,
                "message": f"Test {report_type} report sent to {email}" if result else "Failed to send report"
            }
        else:
            # Send to all admins
            if report_type == "monthly":
                await send_monthly_report()
            else:
                await send_weekly_report()
            
            return {
                "success": True,
                "message": f"{report_type.title()} report sent to all admins"
            }
    except Exception as e:
        logger.error(f"Failed to send report: {e}")
        raise HTTPException(status_code=500, detail=str(e))
