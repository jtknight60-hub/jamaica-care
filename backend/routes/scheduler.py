"""
Scheduler routes for automated tasks
Provides endpoints to trigger scheduled jobs (weekly reports, etc.)
"""
import os
import logging
import asyncio
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database import get_db
from models import User
from utils import get_current_user

router = APIRouter(prefix="/api/scheduler", tags=["Scheduler"])
logger = logging.getLogger(__name__)

# Secret key for scheduler authentication (set in production)
SCHEDULER_SECRET = os.environ.get('SCHEDULER_SECRET', 'jamaica-care-scheduler-2026')


class SchedulerTrigger(BaseModel):
    secret: str
    job_name: str


class ManualReportRequest(BaseModel):
    user_id: Optional[str] = None  # If None, send to all opted-in volunteers


@router.post("/trigger")
async def trigger_scheduled_job(
    data: SchedulerTrigger,
    background_tasks: BackgroundTasks
):
    """
    Trigger a scheduled job manually or via cron.
    This endpoint can be called by external schedulers (e.g., cron, cloud scheduler)
    """
    if data.secret != SCHEDULER_SECRET:
        raise HTTPException(status_code=401, detail="Invalid scheduler secret")
    
    if data.job_name == "weekly_reports":
        from weekly_reports import send_weekly_reports
        background_tasks.add_task(send_weekly_reports)
        return {
            "success": True,
            "job": "weekly_reports",
            "message": "Weekly reports job triggered",
            "triggered_at": datetime.utcnow().isoformat()
        }
    else:
        raise HTTPException(status_code=400, detail=f"Unknown job: {data.job_name}")


@router.post("/weekly-reports/trigger")
async def trigger_weekly_reports(
    current_user: User = Depends(get_current_user),
    background_tasks: BackgroundTasks = None
):
    """
    Admin endpoint to manually trigger weekly reports.
    Requires admin authentication.
    """
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    from weekly_reports import send_weekly_reports
    
    # Run in background
    background_tasks.add_task(send_weekly_reports)
    
    return {
        "success": True,
        "message": "Weekly reports job started in background",
        "triggered_by": current_user.email,
        "triggered_at": datetime.utcnow().isoformat()
    }


@router.post("/weekly-reports/send-single")
async def send_single_weekly_report(
    data: ManualReportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a weekly report to a specific user (for testing) or current user.
    """
    from weekly_reports import get_volunteer_weekly_stats, send_weekly_email
    from sqlalchemy import select
    
    # Determine target user
    target_user_id = data.user_id or current_user.id
    
    # Get target user
    result = await db.execute(
        select(User).where(User.id == target_user_id)
    )
    target_user = result.scalar_one_or_none()
    
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Only admins can send to other users
    if target_user_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Cannot send reports to other users")
    
    # Get stats and send email
    try:
        stats = await get_volunteer_weekly_stats(target_user.id, db)
        success = await send_weekly_email(
            user_email=target_user.email,
            user_name=target_user.name,
            stats=stats
        )
        
        return {
            "success": success,
            "recipient": target_user.email,
            "stats": stats,
            "sent_at": datetime.utcnow().isoformat() if success else None
        }
    except Exception as e:
        logger.error(f"Failed to send report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send report: {str(e)}")


@router.get("/weekly-reports/preview")
async def preview_weekly_report(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Preview the weekly report content for the current user without sending.
    """
    from weekly_reports import get_volunteer_weekly_stats, generate_weekly_email_html
    from datetime import timedelta
    
    stats = await get_volunteer_weekly_stats(current_user.id, db)
    
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    week_start = week_ago.strftime("%B %d")
    week_end = now.strftime("%B %d, %Y")
    
    html_content = generate_weekly_email_html(current_user.name, stats, week_start, week_end)
    
    return {
        "user": current_user.name,
        "email": current_user.email,
        "stats": stats,
        "week_range": f"{week_start} - {week_end}",
        "html_preview": html_content
    }


@router.get("/status")
async def get_scheduler_status():
    """Get the status of scheduled jobs"""
    return {
        "jobs": [
            {
                "name": "weekly_reports",
                "description": "Send weekly impact summaries to opted-in volunteers",
                "schedule": "Every Monday at 9:00 AM (Jamaica Time)",
                "endpoint": "/api/scheduler/trigger",
                "can_trigger_manually": True
            }
        ],
        "last_checked": datetime.utcnow().isoformat()
    }
