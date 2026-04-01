"""
Weekly Email Reports Service
Sends weekly summary emails to volunteers
"""
import os
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Load dotenv
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

import httpx
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import AsyncSessionLocal
from models import User, Offer, VolunteerStats

logger = logging.getLogger(__name__)

SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
SENDGRID_SENDER_EMAIL = os.environ.get('SENDGRID_SENDER_EMAIL', 'noreply@jamaica-care.com')


async def get_volunteer_weekly_stats(user_id: str, db: AsyncSession) -> dict:
    """Get weekly statistics for a volunteer"""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    
    # Get completed offers this week (volunteer's completed tasks)
    completed_result = await db.execute(
        select(func.count(Offer.id)).where(
            Offer.user_id == user_id,
            Offer.status == 'completed',
            Offer.updated_at >= week_ago
        )
    )
    completed_this_week = completed_result.scalar() or 0
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == user_id)
    )
    stats = stats_result.scalar_one_or_none()
    
    # Get rank
    rank_result = await db.execute(
        select(func.count(VolunteerStats.id)).where(
            VolunteerStats.total_points > (stats.total_points if stats else 0)
        )
    )
    rank = (rank_result.scalar() or 0) + 1
    
    return {
        "completed_this_week": completed_this_week,
        "total_people_helped": stats.requests_completed if stats else 0,
        "total_points": stats.total_points if stats else 0,
        "level": stats.level if stats else 1,
        "rank": rank,
        "hours_this_week": completed_this_week * 2  # Estimate 2 hours per task
    }


def generate_weekly_email_html(user_name: str, stats: dict, week_start: str, week_end: str) -> str:
    """Generate HTML content for weekly summary email"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #1e293b; margin: 0; padding: 0; }}
            .container {{ max-width: 600px; margin: 0 auto; }}
            .header {{ background: linear-gradient(135deg, #1e3a8a, #3b82f6); padding: 40px 30px; text-align: center; }}
            .header h1 {{ color: white; margin: 0; font-size: 28px; }}
            .header p {{ color: rgba(255,255,255,0.8); margin: 10px 0 0; }}
            .content {{ background: #ffffff; padding: 30px; }}
            .greeting {{ font-size: 18px; margin-bottom: 20px; }}
            .stats-grid {{ display: flex; flex-wrap: wrap; gap: 15px; margin: 25px 0; }}
            .stat-card {{ flex: 1; min-width: 120px; background: #f8fafc; border-radius: 12px; padding: 20px; text-align: center; border: 1px solid #e2e8f0; }}
            .stat-value {{ font-size: 32px; font-weight: bold; color: #1e3a8a; }}
            .stat-label {{ font-size: 12px; color: #64748b; text-transform: uppercase; margin-top: 5px; }}
            .highlight-box {{ background: linear-gradient(135deg, rgba(0,176,155,0.1), rgba(150,201,61,0.1)); border: 1px solid rgba(0,176,155,0.3); border-radius: 12px; padding: 20px; margin: 25px 0; }}
            .highlight-box h3 {{ color: #00b09b; margin: 0 0 10px; }}
            .cta-button {{ display: inline-block; background: linear-gradient(135deg, #00b09b, #96c93d); color: white; padding: 14px 30px; text-decoration: none; border-radius: 50px; font-weight: 600; margin-top: 20px; }}
            .footer {{ background: #f8fafc; padding: 25px 30px; text-align: center; color: #64748b; font-size: 12px; }}
            .footer a {{ color: #3b82f6; text-decoration: none; }}
            .week-range {{ color: #64748b; font-size: 14px; margin-top: 5px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🇯🇲 Your Weekly Impact Report</h1>
                <p class="week-range">{week_start} - {week_end}</p>
            </div>
            
            <div class="content">
                <p class="greeting">Hi {user_name}! 👋</p>
                
                <p>Here's a summary of your amazing volunteer work this week. Thank you for making a difference in Jamaica!</p>
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-value" style="color: #00b09b;">{stats['completed_this_week']}</div>
                        <div class="stat-label">Tasks This Week</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value" style="color: #f59e0b;">{stats['hours_this_week']}</div>
                        <div class="stat-label">Hours Volunteered</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value" style="color: #8b5cf6;">#{stats['rank']}</div>
                        <div class="stat-label">Your Rank</div>
                    </div>
                </div>
                
                <div class="highlight-box">
                    <h3>🏆 All-Time Impact</h3>
                    <p style="margin: 0;">
                        You've helped <strong>{stats['total_people_helped']} people</strong> and earned 
                        <strong>{stats['total_points']} points</strong>. You're currently at 
                        <strong>Level {stats['level']}</strong>!
                    </p>
                </div>
                
                {'<div class="highlight-box" style="background: linear-gradient(135deg, rgba(245,158,11,0.1), rgba(249,115,22,0.1)); border-color: rgba(245,158,11,0.3);"><h3 style="color: #f59e0b;">🌟 Great Job!</h3><p style="margin: 0;">You completed ' + str(stats['completed_this_week']) + ' tasks this week! Keep up the amazing work.</p></div>' if stats['completed_this_week'] > 0 else '<div class="highlight-box"><h3>💪 Ready for More?</h3><p style="margin: 0;">Check out available help requests in your area and make someones day!</p></div>'}
                
                <center>
                    <a href="https://jamaica-care.com/volunteer-dashboard" class="cta-button">
                        View Your Dashboard
                    </a>
                </center>
            </div>
            
            <div class="footer">
                <p><strong>Jamaica Care</strong> - Connecting people with disabilities to support across all 14 parishes</p>
                <p>
                    <a href="https://jamaica-care.com/profile">Notification Settings</a> · 
                    <a href="https://jamaica-care.com">Visit Website</a>
                </p>
                <p style="margin-top: 15px;">© 2026 Jamaica Care. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """


async def send_weekly_email(user_email: str, user_name: str, stats: dict) -> bool:
    """Send weekly summary email via SendGrid"""
    if not SENDGRID_API_KEY:
        logger.error("SendGrid API key not configured")
        return False
    
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    week_start = week_ago.strftime("%B %d")
    week_end = now.strftime("%B %d, %Y")
    
    html_content = generate_weekly_email_html(user_name, stats, week_start, week_end)
    
    payload = {
        "personalizations": [{
            "to": [{"email": user_email, "name": user_name}],
            "subject": f"🇯🇲 Your Weekly Impact: {stats['completed_this_week']} Tasks Completed!"
        }],
        "from": {
            "email": SENDGRID_SENDER_EMAIL,
            "name": "Jamaica Care"
        },
        "content": [
            {"type": "text/html", "value": html_content}
        ]
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={
                    "Authorization": f"Bearer {SENDGRID_API_KEY}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=30.0
            )
            
            if response.status_code in [200, 202]:
                logger.info(f"Weekly summary email sent to {user_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.text}")
                return False
    except Exception as e:
        logger.error(f"Failed to send weekly email: {str(e)}")
        return False


async def send_weekly_reports():
    """Send weekly reports to all volunteers who have opted in"""
    logger.info("Starting weekly email reports job...")
    
    async with AsyncSessionLocal() as db:
        # Get volunteers who opted in for weekly summary
        result = await db.execute(
            select(User).where(
                User.role == 'volunteer',
                User.notify_weekly_summary == True
            )
        )
        volunteers = result.scalars().all()
        
        sent_count = 0
        push_sent = 0
        
        for volunteer in volunteers:
            try:
                stats = await get_volunteer_weekly_stats(volunteer.id, db)
                
                # Send email
                email_success = await send_weekly_email(
                    user_email=volunteer.email,
                    user_name=volunteer.name,
                    stats=stats
                )
                if email_success:
                    sent_count += 1
                
                # Send push notification if user has push enabled
                if hasattr(volunteer, 'notify_push') and volunteer.notify_push:
                    try:
                        from services.notification_triggers import notify_weekly_progress
                        push_success = await notify_weekly_progress(
                            volunteer_id=volunteer.id,
                            tasks_completed=stats['completed_this_week'],
                            points_earned=stats['total_points'],
                            rank=stats['rank'],
                            db=db
                        )
                        if push_success:
                            push_sent += 1
                    except Exception as pe:
                        logger.warning(f"Push notification failed for {volunteer.id}: {pe}")
                        
            except Exception as e:
                logger.error(f"Error sending weekly report to {volunteer.email}: {str(e)}")
        
        logger.info(f"Weekly reports sent: {sent_count} emails, {push_sent} push notifications / {len(volunteers)} volunteers")
        return {"sent_emails": sent_count, "sent_push": push_sent, "total": len(volunteers)}
