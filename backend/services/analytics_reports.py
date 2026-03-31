"""
Automated Analytics Email Reports
Sends weekly and monthly summary emails to admins
"""
import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database import AsyncSessionLocal
from models import User, Request as HelpRequest, Donation, VolunteerStats, ParishSponsor, BusinessBadge
from email_service import send_email

logger = logging.getLogger(__name__)

# Admin emails for reports (can be configured via environment)
ADMIN_REPORT_EMAILS = os.environ.get('ADMIN_REPORT_EMAILS', '').split(',')


async def get_analytics_summary(db: AsyncSession, period_days: int = 7):
    """Generate analytics summary for the specified period"""
    
    period_start = datetime.utcnow() - timedelta(days=period_days)
    
    # User Statistics
    total_users_result = await db.execute(select(func.count(User.id)))
    total_users = total_users_result.scalar() or 0
    
    new_users_result = await db.execute(
        select(func.count(User.id)).where(User.created_at >= period_start)
    )
    new_users = new_users_result.scalar() or 0
    
    new_volunteers_result = await db.execute(
        select(func.count(User.id)).where(
            and_(User.role == 'volunteer', User.created_at >= period_start)
        )
    )
    new_volunteers = new_volunteers_result.scalar() or 0
    
    # Request Statistics
    new_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(HelpRequest.created_at >= period_start)
    )
    new_requests = new_requests_result.scalar() or 0
    
    completed_requests_result = await db.execute(
        select(func.count(HelpRequest.id)).where(
            and_(HelpRequest.status == 'completed', HelpRequest.updated_at >= period_start)
        )
    )
    completed_requests = completed_requests_result.scalar() or 0
    
    # Donation Statistics
    period_donations_result = await db.execute(
        select(func.sum(Donation.amount)).where(
            and_(Donation.status == 'completed', Donation.created_at >= period_start)
        )
    )
    period_donations = period_donations_result.scalar() or 0
    
    donation_count_result = await db.execute(
        select(func.count(Donation.id)).where(
            and_(Donation.status == 'completed', Donation.created_at >= period_start)
        )
    )
    donation_count = donation_count_result.scalar() or 0
    
    # Top Volunteers
    top_volunteers_result = await db.execute(
        select(VolunteerStats, User)
        .join(User, VolunteerStats.user_id == User.id)
        .order_by(VolunteerStats.total_points.desc())
        .limit(5)
    )
    top_volunteers = [
        {"name": user.name, "points": stats.total_points, "completed": stats.requests_completed}
        for stats, user in top_volunteers_result.all()
    ]
    
    # Active Sponsors
    active_sponsors_result = await db.execute(
        select(func.count(ParishSponsor.id)).where(ParishSponsor.status == 'active')
    )
    active_sponsors = active_sponsors_result.scalar() or 0
    
    # Verified Badges
    verified_badges_result = await db.execute(
        select(func.count(BusinessBadge.id)).where(BusinessBadge.status == 'verified')
    )
    verified_badges = verified_badges_result.scalar() or 0
    
    return {
        "period_days": period_days,
        "period_start": period_start.strftime("%B %d, %Y"),
        "period_end": datetime.utcnow().strftime("%B %d, %Y"),
        "users": {
            "total": total_users,
            "new": new_users,
            "new_volunteers": new_volunteers
        },
        "requests": {
            "new": new_requests,
            "completed": completed_requests
        },
        "revenue": {
            "donations": float(period_donations),
            "donation_count": donation_count,
            "active_sponsors": active_sponsors,
            "verified_badges": verified_badges
        },
        "top_volunteers": top_volunteers
    }


def generate_weekly_report_html(data: dict) -> str:
    """Generate HTML for weekly report email"""
    
    top_volunteers_html = ""
    for i, vol in enumerate(data.get("top_volunteers", []), 1):
        top_volunteers_html += f"""
        <tr>
            <td style="padding: 8px; border-bottom: 1px solid #e0e0e0;">{i}. {vol['name']}</td>
            <td style="padding: 8px; border-bottom: 1px solid #e0e0e0; text-align: center;">{vol['points']} pts</td>
            <td style="padding: 8px; border-bottom: 1px solid #e0e0e0; text-align: center;">{vol['completed']}</td>
        </tr>
        """
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; font-size: 24px; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .stat-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin: 20px 0; }}
            .stat-card {{ background: #f8fafc; padding: 15px; border-radius: 8px; text-align: center; }}
            .stat-value {{ font-size: 28px; font-weight: 700; color: #1f2937; }}
            .stat-label {{ font-size: 12px; color: #6b7280; text-transform: uppercase; }}
            .section-title {{ font-size: 16px; font-weight: 600; color: #374151; margin: 20px 0 10px; border-bottom: 2px solid #e5e7eb; padding-bottom: 5px; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .highlight {{ color: #10b981; font-weight: 600; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📊 Weekly Analytics Report</h1>
                <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0;">{data['period_start']} - {data['period_end']}</p>
            </div>
            <div class="content">
                <h2>Hello Admin!</h2>
                <p>Here's your weekly summary for Jamaica Care:</p>
                
                <div class="stat-grid">
                    <div class="stat-card">
                        <div class="stat-value highlight">+{data['users']['new']}</div>
                        <div class="stat-label">New Users</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">{data['users']['total']}</div>
                        <div class="stat-label">Total Users</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value highlight">+{data['users']['new_volunteers']}</div>
                        <div class="stat-label">New Volunteers</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">{data['requests']['completed']}</div>
                        <div class="stat-label">Requests Completed</div>
                    </div>
                </div>
                
                <div class="section-title">💰 Revenue</div>
                <div class="stat-grid">
                    <div class="stat-card">
                        <div class="stat-value">${data['revenue']['donations']:,.2f}</div>
                        <div class="stat-label">{data['revenue']['donation_count']} Donations</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">{data['revenue']['active_sponsors']}</div>
                        <div class="stat-label">Active Sponsors</div>
                    </div>
                </div>
                
                <div class="section-title">🏆 Top Volunteers</div>
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background: #f3f4f6;">
                            <th style="padding: 10px; text-align: left;">Name</th>
                            <th style="padding: 10px; text-align: center;">Points</th>
                            <th style="padding: 10px; text-align: center;">Completed</th>
                        </tr>
                    </thead>
                    <tbody>
                        {top_volunteers_html if top_volunteers_html else '<tr><td colspan="3" style="padding: 15px; text-align: center; color: #666;">No volunteer data yet</td></tr>'}
                    </tbody>
                </table>
                
                <p style="margin-top: 30px;">
                    <a href="https://jamaica-care.com/admin-dashboard" style="display: inline-block; background: #3b82f6; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">View Full Dashboard</a>
                </p>
                
                <p style="color: #666; font-size: 14px; margin-top: 20px;">
                    One Love,<br>
                    <strong>Jamaica Care Platform</strong>
                </p>
            </div>
            <div class="footer">
                <p>This is an automated report. To unsubscribe, update your admin settings.</p>
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """


def generate_monthly_report_html(data: dict) -> str:
    """Generate HTML for monthly report email"""
    
    top_volunteers_html = ""
    for i, vol in enumerate(data.get("top_volunteers", []), 1):
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        top_volunteers_html += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #e0e0e0;">{medal} {vol['name']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e0e0e0; text-align: center; font-weight: 600;">{vol['points']}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e0e0e0; text-align: center;">{vol['completed']} requests</td>
        </tr>
        """
    
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 650px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 40px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; font-size: 28px; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .big-stat {{ text-align: center; padding: 30px; background: linear-gradient(135deg, #f0fdf4, #ecfdf5); border-radius: 12px; margin: 20px 0; }}
            .big-stat .value {{ font-size: 48px; font-weight: 700; color: #059669; }}
            .big-stat .label {{ font-size: 16px; color: #374151; margin-top: 5px; }}
            .stat-row {{ display: flex; justify-content: space-between; padding: 15px 0; border-bottom: 1px solid #e5e7eb; }}
            .stat-row:last-child {{ border-bottom: none; }}
            .stat-row .label {{ color: #6b7280; }}
            .stat-row .value {{ font-weight: 600; color: #1f2937; }}
            .section {{ margin: 30px 0; }}
            .section-title {{ font-size: 18px; font-weight: 600; color: #1f2937; margin-bottom: 15px; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📈 Monthly Performance Report</h1>
                <p style="color: rgba(255,255,255,0.9); margin: 15px 0 0; font-size: 16px;">{data['period_start']} - {data['period_end']}</p>
            </div>
            <div class="content">
                <h2>Monthly Highlights</h2>
                
                <div class="big-stat">
                    <div class="value">${data['revenue']['donations']:,.2f}</div>
                    <div class="label">Total Donations This Month</div>
                </div>
                
                <div class="section">
                    <div class="section-title">👥 User Growth</div>
                    <div class="stat-row">
                        <span class="label">New Users</span>
                        <span class="value" style="color: #10b981;">+{data['users']['new']}</span>
                    </div>
                    <div class="stat-row">
                        <span class="label">New Volunteers</span>
                        <span class="value" style="color: #10b981;">+{data['users']['new_volunteers']}</span>
                    </div>
                    <div class="stat-row">
                        <span class="label">Total Platform Users</span>
                        <span class="value">{data['users']['total']}</span>
                    </div>
                </div>
                
                <div class="section">
                    <div class="section-title">🤝 Community Impact</div>
                    <div class="stat-row">
                        <span class="label">Help Requests Received</span>
                        <span class="value">{data['requests']['new']}</span>
                    </div>
                    <div class="stat-row">
                        <span class="label">Requests Fulfilled</span>
                        <span class="value" style="color: #10b981;">{data['requests']['completed']}</span>
                    </div>
                </div>
                
                <div class="section">
                    <div class="section-title">💼 Business Partners</div>
                    <div class="stat-row">
                        <span class="label">Active Parish Sponsors</span>
                        <span class="value">{data['revenue']['active_sponsors']}</span>
                    </div>
                    <div class="stat-row">
                        <span class="label">Verified Businesses</span>
                        <span class="value">{data['revenue']['verified_badges']}</span>
                    </div>
                </div>
                
                <div class="section">
                    <div class="section-title">🏆 Top Volunteers of the Month</div>
                    <table style="width: 100%; border-collapse: collapse; background: #f9fafb; border-radius: 8px; overflow: hidden;">
                        <thead>
                            <tr style="background: #1f2937; color: white;">
                                <th style="padding: 12px; text-align: left;">Volunteer</th>
                                <th style="padding: 12px; text-align: center;">Points</th>
                                <th style="padding: 12px; text-align: center;">Impact</th>
                            </tr>
                        </thead>
                        <tbody>
                            {top_volunteers_html if top_volunteers_html else '<tr><td colspan="3" style="padding: 20px; text-align: center; color: #666;">No volunteer data yet</td></tr>'}
                        </tbody>
                    </table>
                </div>
                
                <div style="text-align: center; margin-top: 30px;">
                    <a href="https://jamaica-care.com/admin/advanced-analytics" style="display: inline-block; background: #10b981; color: white; padding: 14px 30px; text-decoration: none; border-radius: 8px; font-weight: 600; font-size: 16px;">View Detailed Analytics</a>
                </div>
                
                <p style="color: #666; font-size: 14px; margin-top: 30px; text-align: center;">
                    Thank you for being part of the Jamaica Care mission.<br>
                    <strong>One Love! 🇯🇲</strong>
                </p>
            </div>
            <div class="footer">
                <p>This is an automated monthly report from Jamaica Care.</p>
                <p>© 2026 Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """


async def send_weekly_report():
    """Send weekly analytics report to all admin emails"""
    
    if not ADMIN_REPORT_EMAILS or ADMIN_REPORT_EMAILS[0] == '':
        # Get admin emails from database
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User.email).where(User.role == 'admin')
            )
            admin_emails = [r[0] for r in result.all()]
    else:
        admin_emails = [e.strip() for e in ADMIN_REPORT_EMAILS if e.strip()]
    
    if not admin_emails:
        logger.warning("No admin emails configured for weekly report")
        return
    
    try:
        async with AsyncSessionLocal() as db:
            data = await get_analytics_summary(db, period_days=7)
        
        html_content = generate_weekly_report_html(data)
        subject = f"📊 Jamaica Care Weekly Report - {data['period_end']}"
        
        for email in admin_emails:
            try:
                send_email(email, subject, html_content)
                logger.info(f"Weekly report sent to {email}")
            except Exception as e:
                logger.error(f"Failed to send weekly report to {email}: {e}")
        
    except Exception as e:
        logger.error(f"Failed to generate weekly report: {e}")


async def send_monthly_report():
    """Send monthly analytics report to all admin emails"""
    
    if not ADMIN_REPORT_EMAILS or ADMIN_REPORT_EMAILS[0] == '':
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User.email).where(User.role == 'admin')
            )
            admin_emails = [r[0] for r in result.all()]
    else:
        admin_emails = [e.strip() for e in ADMIN_REPORT_EMAILS if e.strip()]
    
    if not admin_emails:
        logger.warning("No admin emails configured for monthly report")
        return
    
    try:
        async with AsyncSessionLocal() as db:
            data = await get_analytics_summary(db, period_days=30)
        
        html_content = generate_monthly_report_html(data)
        month_name = datetime.utcnow().strftime("%B %Y")
        subject = f"📈 Jamaica Care Monthly Report - {month_name}"
        
        for email in admin_emails:
            try:
                send_email(email, subject, html_content)
                logger.info(f"Monthly report sent to {email}")
            except Exception as e:
                logger.error(f"Failed to send monthly report to {email}: {e}")
        
    except Exception as e:
        logger.error(f"Failed to generate monthly report: {e}")


# For testing: Manually trigger report
async def send_test_report(email: str, report_type: str = "weekly"):
    """Send a test report to a specific email"""
    
    async with AsyncSessionLocal() as db:
        if report_type == "monthly":
            data = await get_analytics_summary(db, period_days=30)
            html_content = generate_monthly_report_html(data)
            subject = f"📈 [TEST] Jamaica Care Monthly Report"
        else:
            data = await get_analytics_summary(db, period_days=7)
            html_content = generate_weekly_report_html(data)
            subject = f"📊 [TEST] Jamaica Care Weekly Report"
    
    return send_email(email, subject, html_content)
