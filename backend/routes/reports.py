"""
Impact Reports and Analytics routes
"""
import io
import csv
import json
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select, func, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import User, Request as HelpRequest, Offer, Donation, VolunteerStats, Review
from utils import get_current_user

router = APIRouter(prefix="/api/reports", tags=["Reports & Analytics"])


# ============== IMPACT REPORTS ==============
class ImpactReportResponse(BaseModel):
    period: str
    total_requests: int
    completed_requests: int
    active_volunteers: int
    people_helped: int
    total_donations: float
    avg_response_time_hours: Optional[float]
    top_parishes: List[dict]
    top_categories: List[dict]
    volunteer_hours_estimate: float


@router.get("/impact")
async def get_impact_report(
    period: str = Query("month", description="month, quarter, year, all"),
    db: AsyncSession = Depends(get_db)
):
    """Get platform impact report"""
    
    # Calculate date range
    now = datetime.utcnow()
    if period == "month":
        start_date = now - timedelta(days=30)
        period_label = "Last 30 Days"
    elif period == "quarter":
        start_date = now - timedelta(days=90)
        period_label = "Last 90 Days"
    elif period == "year":
        start_date = now - timedelta(days=365)
        period_label = "Last 12 Months"
    else:
        start_date = datetime(2020, 1, 1)
        period_label = "All Time"
    
    # Total requests
    total_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.created_at >= start_date)
    )
    total_requests = total_requests_result.scalar() or 0
    
    # Completed requests
    completed_result = await db.execute(
        select(func.count(HelpRequest.id)).where(
            and_(
                HelpRequest.created_at >= start_date,
                HelpRequest.status == 'completed'
            )
        )
    )
    completed_requests = completed_result.scalar() or 0
    
    # Active volunteers
    volunteers_result = await db.execute(
        select(func.count(User.id)).where(
            and_(
                User.role == 'volunteer',
                User.is_active == True
            )
        )
    )
    active_volunteers = volunteers_result.scalar() or 0
    
    # People helped (unique users with completed requests)
    people_helped_result = await db.execute(
        select(func.count(func.distinct(HelpRequest.user_id))).where(
            and_(
                HelpRequest.created_at >= start_date,
                HelpRequest.status == 'completed'
            )
        )
    )
    people_helped = people_helped_result.scalar() or 0
    
    # Total donations
    donations_result = await db.execute(
        select(func.sum(Donation.amount)).where(
            and_(
                Donation.created_at >= start_date,
                Donation.status == 'completed'
            )
        )
    )
    total_donations = donations_result.scalar() or 0.0
    
    # Top parishes
    parishes_result = await db.execute(
        select(HelpRequest.parish, func.count(HelpRequest.id).label('count'))
        .where(
            and_(
                HelpRequest.created_at >= start_date,
                HelpRequest.parish.isnot(None)
            )
        )
        .group_by(HelpRequest.parish)
        .order_by(func.count(HelpRequest.id).desc())
        .limit(5)
    )
    top_parishes = [{"parish": row[0], "count": row[1]} for row in parishes_result.fetchall()]
    
    # Top categories
    categories_result = await db.execute(
        select(HelpRequest.category, func.count(HelpRequest.id).label('count'))
        .where(
            and_(
                HelpRequest.created_at >= start_date,
                HelpRequest.category.isnot(None)
            )
        )
        .group_by(HelpRequest.category)
        .order_by(func.count(HelpRequest.id).desc())
        .limit(5)
    )
    top_categories = [{"category": row[0], "count": row[1]} for row in categories_result.fetchall()]
    
    # Estimate volunteer hours (assume 2 hours per completed request)
    volunteer_hours = completed_requests * 2.0
    
    return {
        "period": period_label,
        "total_requests": total_requests,
        "completed_requests": completed_requests,
        "completion_rate": round((completed_requests / total_requests * 100) if total_requests > 0 else 0, 1),
        "active_volunteers": active_volunteers,
        "people_helped": people_helped,
        "total_donations": round(total_donations, 2),
        "volunteer_hours_estimate": volunteer_hours,
        "top_parishes": top_parishes,
        "top_categories": top_categories,
        "generated_at": datetime.utcnow().isoformat()
    }


@router.get("/impact/export")
async def export_impact_report(
    format: str = Query("csv", description="csv or json"),
    period: str = Query("month"),
    db: AsyncSession = Depends(get_db)
):
    """Export impact report as CSV or JSON"""
    
    # Get the report data
    now = datetime.utcnow()
    if period == "month":
        start_date = now - timedelta(days=30)
    elif period == "quarter":
        start_date = now - timedelta(days=90)
    elif period == "year":
        start_date = now - timedelta(days=365)
    else:
        start_date = datetime(2020, 1, 1)
    
    # Get all completed requests with details
    requests_result = await db.execute(
        select(HelpRequest)
        .where(
            and_(
                HelpRequest.created_at >= start_date,
                HelpRequest.status == 'completed'
            )
        )
        .order_by(HelpRequest.created_at.desc())
    )
    requests = requests_result.scalars().all()
    
    if format == "json":
        return {
            "period": period,
            "exported_at": datetime.utcnow().isoformat(),
            "total_completed": len(requests),
            "requests": [
                {
                    "id": r.id,
                    "title": r.title,
                    "category": r.category,
                    "parish": r.parish,
                    "urgency": r.urgency,
                    "completed_at": r.updated_at.isoformat() if r.updated_at else None
                }
                for r in requests
            ]
        }
    else:
        # CSV format
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Title", "Category", "Parish", "Urgency", "Completed At"])
        
        for r in requests:
            writer.writerow([
                r.id,
                r.title,
                r.category or "",
                r.parish or "",
                r.urgency or "",
                r.updated_at.isoformat() if r.updated_at else ""
            ])
        
        csv_content = output.getvalue()
        
        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=jamaica_care_impact_{period}_{datetime.utcnow().strftime('%Y%m%d')}.csv"
            }
        )


# ============== MONTHLY STATS FOR CHARTS ==============
@router.get("/monthly-stats")
async def get_monthly_stats(
    months: int = Query(12, description="Number of months to fetch"),
    db: AsyncSession = Depends(get_db)
):
    """Get monthly statistics for charts"""
    
    stats = []
    now = datetime.utcnow()
    
    for i in range(months):
        month_start = (now.replace(day=1) - timedelta(days=30*i)).replace(day=1)
        if i == 0:
            month_end = now
        else:
            next_month = month_start.replace(day=28) + timedelta(days=4)
            month_end = next_month.replace(day=1) - timedelta(days=1)
        
        # Requests created
        requests_result = await db.execute(
            select(func.count(HelpRequest.id)).where(
                and_(
                    HelpRequest.created_at >= month_start,
                    HelpRequest.created_at < month_end + timedelta(days=1)
                )
            )
        )
        requests_count = requests_result.scalar() or 0
        
        # Completed requests
        completed_result = await db.execute(
            select(func.count(HelpRequest.id)).where(
                and_(
                    HelpRequest.created_at >= month_start,
                    HelpRequest.created_at < month_end + timedelta(days=1),
                    HelpRequest.status == 'completed'
                )
            )
        )
        completed_count = completed_result.scalar() or 0
        
        # New volunteers
        volunteers_result = await db.execute(
            select(func.count(User.id)).where(
                and_(
                    User.role == 'volunteer',
                    User.created_at >= month_start,
                    User.created_at < month_end + timedelta(days=1)
                )
            )
        )
        new_volunteers = volunteers_result.scalar() or 0
        
        stats.append({
            "month": month_start.strftime("%b %Y"),
            "requests": requests_count,
            "completed": completed_count,
            "new_volunteers": new_volunteers
        })
    
    return {"stats": list(reversed(stats))}


# ============== VOLUNTEER LEADERBOARD ==============
@router.get("/volunteer-leaderboard")
async def get_volunteer_leaderboard(
    limit: int = Query(20, description="Number of volunteers to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get top volunteers by points"""
    
    result = await db.execute(
        select(VolunteerStats, User)
        .join(User, VolunteerStats.user_id == User.id)
        .where(User.is_active == True)
        .order_by(VolunteerStats.total_points.desc())
        .limit(limit)
    )
    
    leaderboard = []
    for row in result.fetchall():
        stats, user = row
        leaderboard.append({
            "rank": len(leaderboard) + 1,
            "user_id": user.id,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "parish": user.parish,
            "total_points": stats.total_points,
            "requests_completed": stats.requests_completed,
            "level": stats.level,
            "badges": json.loads(stats.badges) if stats.badges else []
        })
    
    return {"leaderboard": leaderboard}


# ============== PARISH STATISTICS ==============
@router.get("/parish-stats")
async def get_parish_stats(
    db: AsyncSession = Depends(get_db)
):
    """Get statistics by parish"""
    
    # Requests per parish
    requests_result = await db.execute(
        select(HelpRequest.parish, func.count(HelpRequest.id).label('total'))
        .where(HelpRequest.parish.isnot(None))
        .group_by(HelpRequest.parish)
    )
    
    parish_stats = {}
    for row in requests_result.fetchall():
        parish_stats[row[0]] = {"requests": row[1], "volunteers": 0, "completed": 0}
    
    # Volunteers per parish
    volunteers_result = await db.execute(
        select(User.parish, func.count(User.id).label('total'))
        .where(
            and_(
                User.role == 'volunteer',
                User.parish.isnot(None)
            )
        )
        .group_by(User.parish)
    )
    
    for row in volunteers_result.fetchall():
        if row[0] in parish_stats:
            parish_stats[row[0]]["volunteers"] = row[1]
        else:
            parish_stats[row[0]] = {"requests": 0, "volunteers": row[1], "completed": 0}
    
    # Completed per parish
    completed_result = await db.execute(
        select(HelpRequest.parish, func.count(HelpRequest.id).label('total'))
        .where(
            and_(
                HelpRequest.parish.isnot(None),
                HelpRequest.status == 'completed'
            )
        )
        .group_by(HelpRequest.parish)
    )
    
    for row in completed_result.fetchall():
        if row[0] in parish_stats:
            parish_stats[row[0]]["completed"] = row[1]
    
    return {
        "parishes": [
            {"parish": k, **v} for k, v in parish_stats.items()
        ]
    }
