"""
Volunteer Impact Dashboard routes
Provides personalized stats and shareable social cards
"""
import os
import io
import base64
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

# Load dotenv
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

from database import get_db
from models import User, Request as HelpRequest, Offer, VolunteerStats
from utils import get_current_user

router = APIRouter(prefix="/api/impact", tags=["Volunteer Impact"])
logger = logging.getLogger(__name__)


@router.get("/stats")
async def get_impact_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive impact statistics for the current volunteer"""
    logger.info(f"Impact stats requested by user: {current_user.id if current_user else 'None'}")
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    # Get completed offers this month (volunteer's accepted offers that were completed)
    # Use timezone-naive datetime to match DB schema
    now = datetime.utcnow()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    monthly_result = await db.execute(
        select(func.count(Offer.id)).where(
            Offer.user_id == current_user.id,
            Offer.status == 'completed',
            Offer.updated_at >= start_of_month
        )
    )
    monthly_completions = monthly_result.scalar() or 0
    
    # Get total completed offers
    total_result = await db.execute(
        select(func.count(Offer.id)).where(
            Offer.user_id == current_user.id,
            Offer.status == 'completed'
        )
    )
    total_completions = total_result.scalar() or 0
    
    # Get this week's completions
    start_of_week = now - timedelta(days=now.weekday())
    start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
    
    weekly_result = await db.execute(
        select(func.count(Offer.id)).where(
            Offer.user_id == current_user.id,
            Offer.status == 'completed',
            Offer.updated_at >= start_of_week
        )
    )
    weekly_completions = weekly_result.scalar() or 0
    
    # Calculate hours volunteered (estimate: 2 hours per completed request)
    estimated_hours = total_completions * 2
    monthly_hours = monthly_completions * 2
    
    # Get rank among all volunteers
    rank_result = await db.execute(
        select(func.count(VolunteerStats.id)).where(
            VolunteerStats.total_points > (stats.total_points if stats else 0)
        )
    )
    rank = (rank_result.scalar() or 0) + 1
    
    # Get total volunteer count
    total_volunteers_result = await db.execute(
        select(func.count(User.id)).where(User.role == 'volunteer')
    )
    total_volunteers = total_volunteers_result.scalar() or 1
    
    # Parse badges from JSON string
    badges_list = []
    if stats and stats.badges:
        import json
        try:
            badges_list = json.loads(stats.badges) if isinstance(stats.badges, str) else stats.badges
        except:
            badges_list = []
    
    return {
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "avatar_url": current_user.avatar_url,
            "parish": current_user.parish,
            "member_since": current_user.created_at.isoformat() if current_user.created_at else None
        },
        "stats": {
            "total_people_helped": stats.requests_completed if stats else 0,
            "requests_completed": total_completions,
            "monthly_completions": monthly_completions,
            "weekly_completions": weekly_completions,
            "points": stats.total_points if stats else 0,
            "level": stats.level if stats else 1,
            "badges": badges_list,
            "total_hours": estimated_hours,
            "monthly_hours": monthly_hours,
            "rank": rank,
            "total_volunteers": total_volunteers,
            "percentile": round(((total_volunteers - rank) / total_volunteers) * 100, 1) if total_volunteers > 0 else 0
        },
        "achievements": {
            "is_verified": current_user.is_verified,
            "training_completed": current_user.training_completed if hasattr(current_user, 'training_completed') else False,
            "badge_count": len(badges_list)
        }
    }


@router.get("/social-card")
async def generate_social_card(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a shareable social card image for the volunteer"""
    from reportlab.lib.pagesizes import landscape
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    
    # Get stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    # Get completed offers count (volunteer's completed assignments)
    completed_result = await db.execute(
        select(func.count(Offer.id)).where(
            Offer.user_id == current_user.id,
            Offer.status == 'completed'
        )
    )
    completed_count = completed_result.scalar() or 0
    
    # Create image using reportlab
    buffer = io.BytesIO()
    
    # Social card size (1200x630 - standard OG image size)
    width, height = 600, 315
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    # Background gradient (dark theme)
    c.setFillColor(HexColor('#0f172a'))
    c.rect(0, 0, width, height, fill=True, stroke=False)
    
    # Accent gradient bar at top
    c.setFillColor(HexColor('#00b09b'))
    c.rect(0, height - 8, width, 8, fill=True, stroke=False)
    
    # Jamaica Care branding
    c.setFillColor(HexColor('#ffffff'))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(30, height - 45, "Jamaica Care")
    
    # Verified badge if applicable
    if current_user.is_verified:
        c.setFillColor(HexColor('#10b981'))
        c.setFont("Helvetica", 10)
        c.drawString(150, height - 45, "✓ Verified Volunteer")
    
    # Volunteer name
    c.setFillColor(HexColor('#ffffff'))
    c.setFont("Helvetica-Bold", 28)
    c.drawString(30, height - 100, current_user.name or "Volunteer")
    
    # Parish
    c.setFillColor(HexColor('#94a3b8'))
    c.setFont("Helvetica", 14)
    c.drawString(30, height - 125, f"📍 {current_user.parish or 'Jamaica'}")
    
    # Stats boxes
    stats_y = 100
    box_width = 160
    
    # People Helped
    c.setFillColor(HexColor('#1e293b'))
    c.roundRect(30, stats_y - 60, box_width, 70, 10, fill=True, stroke=False)
    c.setFillColor(HexColor('#00b09b'))
    c.setFont("Helvetica-Bold", 28)
    people_helped = stats.requests_completed if stats else 0
    c.drawCentredString(30 + box_width/2, stats_y - 15, str(people_helped))
    c.setFillColor(HexColor('#94a3b8'))
    c.setFont("Helvetica", 11)
    c.drawCentredString(30 + box_width/2, stats_y - 45, "People Helped")
    
    # Points
    c.setFillColor(HexColor('#1e293b'))
    c.roundRect(210, stats_y - 60, box_width, 70, 10, fill=True, stroke=False)
    c.setFillColor(HexColor('#f59e0b'))
    c.setFont("Helvetica-Bold", 28)
    points = stats.total_points if stats else 0
    c.drawCentredString(210 + box_width/2, stats_y - 15, str(points))
    c.setFillColor(HexColor('#94a3b8'))
    c.setFont("Helvetica", 11)
    c.drawCentredString(210 + box_width/2, stats_y - 45, "Points Earned")
    
    # Level
    c.setFillColor(HexColor('#1e293b'))
    c.roundRect(390, stats_y - 60, box_width, 70, 10, fill=True, stroke=False)
    c.setFillColor(HexColor('#8b5cf6'))
    c.setFont("Helvetica-Bold", 28)
    level = stats.level if stats else 1
    c.drawCentredString(390 + box_width/2, stats_y - 15, f"Lv{level}")
    c.setFillColor(HexColor('#94a3b8'))
    c.setFont("Helvetica", 11)
    c.drawCentredString(390 + box_width/2, stats_y - 45, "Current Level")
    
    # Footer
    c.setFillColor(HexColor('#64748b'))
    c.setFont("Helvetica", 10)
    c.drawString(30, 20, "Join me in making a difference! 🇯🇲")
    c.drawRightString(width - 30, 20, "jamaica-care.com")
    
    c.save()
    buffer.seek(0)
    
    # Return as PNG (convert PDF to image would need additional library)
    # For now, return as base64 encoded PDF that can be converted client-side
    pdf_bytes = buffer.getvalue()
    
    return {
        "card_data": base64.b64encode(pdf_bytes).decode('utf-8'),
        "format": "pdf",
        "stats": {
            "people_helped": people_helped,
            "points": points,
            "level": level
        },
        "share_text": f"I've helped {people_helped} people through Jamaica Care! 🇯🇲 Join me in making a difference. #JamaicaCare #Volunteer"
    }


@router.get("/milestones")
async def get_milestones(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer milestones and achievements"""
    
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    people_helped = stats.requests_completed if stats else 0
    points = stats.total_points if stats else 0
    
    milestones = [
        {"id": "first_help", "name": "First Helper", "description": "Help your first person", "target": 1, "current": people_helped, "completed": people_helped >= 1, "icon": "fa-hand-holding-heart", "color": "#10b981"},
        {"id": "helper_5", "name": "Community Friend", "description": "Help 5 people", "target": 5, "current": people_helped, "completed": people_helped >= 5, "icon": "fa-users", "color": "#3b82f6"},
        {"id": "helper_10", "name": "Dedicated Volunteer", "description": "Help 10 people", "target": 10, "current": people_helped, "completed": people_helped >= 10, "icon": "fa-star", "color": "#f59e0b"},
        {"id": "helper_25", "name": "Community Champion", "description": "Help 25 people", "target": 25, "current": people_helped, "completed": people_helped >= 25, "icon": "fa-trophy", "color": "#8b5cf6"},
        {"id": "helper_50", "name": "Impact Leader", "description": "Help 50 people", "target": 50, "current": people_helped, "completed": people_helped >= 50, "icon": "fa-crown", "color": "#ec4899"},
        {"id": "helper_100", "name": "Jamaica Care Hero", "description": "Help 100 people", "target": 100, "current": people_helped, "completed": people_helped >= 100, "icon": "fa-medal", "color": "#ffd700"},
        {"id": "points_100", "name": "Rising Star", "description": "Earn 100 points", "target": 100, "current": points, "completed": points >= 100, "icon": "fa-bolt", "color": "#06b6d4"},
        {"id": "points_500", "name": "Super Volunteer", "description": "Earn 500 points", "target": 500, "current": points, "completed": points >= 500, "icon": "fa-fire", "color": "#ef4444"},
        {"id": "points_1000", "name": "Legend", "description": "Earn 1000 points", "target": 1000, "current": points, "completed": points >= 1000, "icon": "fa-gem", "color": "#a855f7"},
    ]
    
    completed_count = sum(1 for m in milestones if m["completed"])
    
    return {
        "milestones": milestones,
        "completed_count": completed_count,
        "total_count": len(milestones),
        "completion_percentage": round((completed_count / len(milestones)) * 100, 1)
    }


@router.get("/badge-card/{badge_id}")
async def generate_badge_card(
    badge_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a shareable social card for a specific badge/milestone achievement"""
    from reportlab.lib.colors import HexColor
    from reportlab.pdfgen import canvas
    
    # Get volunteer stats
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    people_helped = stats.requests_completed if stats else 0
    points = stats.total_points if stats else 0
    
    # Define all badges with their requirements
    badges = {
        "first_help": {"name": "First Helper", "description": "Help your first person", "target": 1, "current": people_helped, "color": "#10b981", "icon": "🤝"},
        "helper_5": {"name": "Community Friend", "description": "Help 5 people", "target": 5, "current": people_helped, "color": "#3b82f6", "icon": "👥"},
        "helper_10": {"name": "Dedicated Volunteer", "description": "Help 10 people", "target": 10, "current": people_helped, "color": "#f59e0b", "icon": "⭐"},
        "helper_25": {"name": "Community Champion", "description": "Help 25 people", "target": 25, "current": people_helped, "color": "#8b5cf6", "icon": "🏆"},
        "helper_50": {"name": "Impact Leader", "description": "Help 50 people", "target": 50, "current": people_helped, "color": "#ec4899", "icon": "👑"},
        "helper_100": {"name": "Jamaica Care Hero", "description": "Help 100 people", "target": 100, "current": people_helped, "color": "#ffd700", "icon": "🥇"},
        "points_100": {"name": "Rising Star", "description": "Earn 100 points", "target": 100, "current": points, "color": "#06b6d4", "icon": "⚡"},
        "points_500": {"name": "Super Volunteer", "description": "Earn 500 points", "target": 500, "current": points, "color": "#ef4444", "icon": "🔥"},
        "points_1000": {"name": "Legend", "description": "Earn 1000 points", "target": 1000, "current": points, "color": "#a855f7", "icon": "💎"},
    }
    
    if badge_id not in badges:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Badge not found")
    
    badge = badges[badge_id]
    is_earned = badge["current"] >= badge["target"]
    
    # Create badge card using reportlab
    buffer = io.BytesIO()
    
    # Card size (1200x630 standard OG size, scaled down)
    width, height = 600, 315
    c = canvas.Canvas(buffer, pagesize=(width, height))
    
    # Background
    c.setFillColor(HexColor('#0f172a'))
    c.rect(0, 0, width, height, fill=True, stroke=False)
    
    # Badge color accent bar
    c.setFillColor(HexColor(badge["color"]))
    c.rect(0, height - 10, width, 10, fill=True, stroke=False)
    
    # Badge circle with glow effect
    center_x = width // 2
    badge_y = height - 120
    
    # Outer glow
    if is_earned:
        c.setFillColor(HexColor(badge["color"]))
        c.setFillAlpha(0.3)
        c.circle(center_x, badge_y, 70, fill=True, stroke=False)
        c.setFillAlpha(1.0)
    
    # Badge circle
    c.setFillColor(HexColor(badge["color"] if is_earned else "#374151"))
    c.circle(center_x, badge_y, 55, fill=True, stroke=False)
    
    # Badge icon (emoji)
    c.setFillColor(HexColor('#ffffff'))
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(center_x, badge_y - 15, badge["icon"])
    
    # Badge name
    c.setFillColor(HexColor('#ffffff'))
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(center_x, badge_y - 80, badge["name"])
    
    # Status text
    status_text = "EARNED!" if is_earned else f"{badge['current']}/{badge['target']} to unlock"
    c.setFillColor(HexColor(badge["color"] if is_earned else "#94a3b8"))
    c.setFont("Helvetica-Bold" if is_earned else "Helvetica", 14)
    c.drawCentredString(center_x, badge_y - 105, status_text)
    
    # User name
    c.setFillColor(HexColor('#94a3b8'))
    c.setFont("Helvetica", 14)
    c.drawCentredString(center_x, 60, f"Achieved by {current_user.name}")
    
    # Jamaica Care branding
    c.setFillColor(HexColor('#64748b'))
    c.setFont("Helvetica", 12)
    c.drawCentredString(center_x, 30, "🇯🇲 Jamaica Care Volunteer")
    
    c.save()
    buffer.seek(0)
    pdf_bytes = buffer.getvalue()
    
    # Generate share text
    if is_earned:
        share_text = f"I just earned the {badge['name']} badge on Jamaica Care! 🎉 {badge['icon']} {badge['description']}. Join me in making a difference! #JamaicaCare #Volunteer"
    else:
        progress_pct = round((badge['current'] / badge['target']) * 100, 1)
        share_text = f"I'm {progress_pct}% of the way to earning the {badge['name']} badge on Jamaica Care! {badge['icon']} #JamaicaCare #Volunteer"
    
    return {
        "badge_id": badge_id,
        "badge_name": badge["name"],
        "badge_description": badge["description"],
        "badge_icon": badge["icon"],
        "badge_color": badge["color"],
        "is_earned": is_earned,
        "progress": {
            "current": badge["current"],
            "target": badge["target"],
            "percentage": min(round((badge["current"] / badge["target"]) * 100, 1), 100)
        },
        "card_data": base64.b64encode(pdf_bytes).decode('utf-8'),
        "format": "pdf",
        "share_text": share_text,
        "share_urls": {
            "twitter": f"https://twitter.com/intent/tweet?text={share_text.replace(' ', '%20')}&url=https://jamaica-care.com",
            "facebook": "https://www.facebook.com/sharer/sharer.php?u=https://jamaica-care.com",
            "whatsapp": f"https://wa.me/?text={share_text.replace(' ', '%20')}%20https://jamaica-care.com"
        }
    }


@router.get("/earned-badges")
async def get_earned_badges(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of all badges the volunteer has earned"""
    stats_result = await db.execute(
        select(VolunteerStats).where(VolunteerStats.user_id == current_user.id)
    )
    stats = stats_result.scalar_one_or_none()
    
    people_helped = stats.requests_completed if stats else 0
    points = stats.total_points if stats else 0
    
    all_badges = [
        {"id": "first_help", "name": "First Helper", "icon": "🤝", "color": "#10b981", "requirement": 1, "type": "people", "earned": people_helped >= 1},
        {"id": "helper_5", "name": "Community Friend", "icon": "👥", "color": "#3b82f6", "requirement": 5, "type": "people", "earned": people_helped >= 5},
        {"id": "helper_10", "name": "Dedicated Volunteer", "icon": "⭐", "color": "#f59e0b", "requirement": 10, "type": "people", "earned": people_helped >= 10},
        {"id": "helper_25", "name": "Community Champion", "icon": "🏆", "color": "#8b5cf6", "requirement": 25, "type": "people", "earned": people_helped >= 25},
        {"id": "helper_50", "name": "Impact Leader", "icon": "👑", "color": "#ec4899", "requirement": 50, "type": "people", "earned": people_helped >= 50},
        {"id": "helper_100", "name": "Jamaica Care Hero", "icon": "🥇", "color": "#ffd700", "requirement": 100, "type": "people", "earned": people_helped >= 100},
        {"id": "points_100", "name": "Rising Star", "icon": "⚡", "color": "#06b6d4", "requirement": 100, "type": "points", "earned": points >= 100},
        {"id": "points_500", "name": "Super Volunteer", "icon": "🔥", "color": "#ef4444", "requirement": 500, "type": "points", "earned": points >= 500},
        {"id": "points_1000", "name": "Legend", "icon": "💎", "color": "#a855f7", "requirement": 1000, "type": "points", "earned": points >= 1000},
    ]
    
    earned_badges = [b for b in all_badges if b["earned"]]
    locked_badges = [b for b in all_badges if not b["earned"]]
    
    # Get next badge to earn
    next_badge = locked_badges[0] if locked_badges else None
    
    return {
        "earned_count": len(earned_badges),
        "total_count": len(all_badges),
        "earned_badges": earned_badges,
        "locked_badges": locked_badges,
        "next_badge": next_badge,
        "stats": {
            "people_helped": people_helped,
            "points": points
        }
    }
