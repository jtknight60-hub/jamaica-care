"""
Miscellaneous routes - translations, parishes, contact form, leaderboard, etc.
"""
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')
import logging
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from models import JAMAICA_PARISHES
from database import get_db

router = APIRouter(tags=["Miscellaneous"])
logger = logging.getLogger(__name__)

# SendGrid configuration
SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
SENDGRID_SENDER_EMAIL = os.environ.get('SENDGRID_SENDER_EMAIL', 'noreply@jamaica-care.com')
CONTACT_RECIPIENT_EMAIL = os.environ.get('CONTACT_EMAIL', 'jamaicacare8@gmail.com')


class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    message: str


# Translations dictionary
TRANSLATIONS = {
    "en": {
        "welcome": "Welcome to Jamaica Care",
        "help_needed": "Help Needed",
        "volunteer": "Volunteer",
        "user": "User",
        "create_request": "Create Request",
        "my_requests": "My Requests",
        "my_offers": "My Offers",
        "profile": "Profile",
        "settings": "Settings",
        "logout": "Logout",
        "login": "Login",
        "register": "Register",
        "email": "Email",
        "password": "Password",
        "name": "Name",
        "submit": "Submit",
        "cancel": "Cancel",
        "save": "Save",
        "delete": "Delete",
        "edit": "Edit",
        "view": "View",
        "search": "Search",
        "filter": "Filter",
        "status_pending": "Pending",
        "status_accepted": "Accepted",
        "status_completed": "Completed",
        "status_cancelled": "Cancelled"
    },
    "jm": {
        "welcome": "Weh Gwaan! Welcome to Jamaica Care",
        "help_needed": "Help Need",
        "volunteer": "Voluntia",
        "user": "Yooza",
        "create_request": "Mek Request",
        "my_requests": "Mi Requests",
        "my_offers": "Mi Offers",
        "profile": "Profile",
        "settings": "Settings",
        "logout": "Log Out",
        "login": "Log Een",
        "register": "Sign Up",
        "email": "Email",
        "password": "Password",
        "name": "Name",
        "submit": "Sen Eet",
        "cancel": "Cancel",
        "save": "Save",
        "delete": "Dash Weh",
        "edit": "Change Eet",
        "view": "Look Pon",
        "search": "Search",
        "filter": "Filter",
        "status_pending": "A Wait",
        "status_accepted": "Tek Up",
        "status_completed": "Done Done",
        "status_cancelled": "Cancel Out"
    }
}


@router.get("/api/translations/{lang}")
async def get_translations(lang: str):
    """Get translations for a specific language"""
    if lang not in TRANSLATIONS:
        lang = "en"
    return {"language": lang, "translations": TRANSLATIONS[lang]}


@router.get("/api/parishes")
async def get_parishes():
    """Get all Jamaica parishes"""
    return {"parishes": JAMAICA_PARISHES}


@router.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "jamaica-care-api"}


@router.post("/api/contact")
async def contact(data: ContactRequest):
    """Handle contact form submissions"""
    try:
        # Try to send email via SendGrid
        if SENDGRID_API_KEY:
            import httpx
            
            email_body = f"""
New contact form submission from Jamaica Care:

Name: {data.name}
Email: {data.email}

Message:
{data.message}

---
This message was sent from the Jamaica Care contact form.
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.sendgrid.com/v3/mail/send",
                    headers={
                        "Authorization": f"Bearer {SENDGRID_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "personalizations": [{"to": [{"email": CONTACT_RECIPIENT_EMAIL}]}],
                        "from": {"email": SENDGRID_SENDER_EMAIL, "name": "Jamaica Care"},
                        "reply_to": {"email": data.email, "name": data.name},
                        "subject": f"Contact Form: Message from {data.name}",
                        "content": [{"type": "text/plain", "value": email_body}]
                    }
                )
                
                if response.status_code in [200, 201, 202]:
                    logger.info(f"Contact email sent successfully from {data.email}")
                else:
                    logger.error(f"SendGrid error: {response.status_code} - {response.text}")
        
        return {
            "success": True,
            "message": "Thank you for your message! We'll get back to you within 24-48 hours."
        }
        
    except Exception as e:
        logger.error(f"Contact form error: {str(e)}")
        # Still return success to user - we can check logs
        return {
            "success": True,
            "message": "Thank you for your message! We'll get back to you within 24-48 hours."
        }


# ============== LEADERBOARD ==============

@router.get("/api/leaderboard")
async def get_leaderboard(
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Get volunteer leaderboard"""
    from models import User, VolunteerStats
    from sqlalchemy import select, outerjoin
    
    # Get volunteers with their stats
    query = select(User, VolunteerStats).outerjoin(
        VolunteerStats, User.id == VolunteerStats.user_id
    ).where(
        User.role == 'volunteer',
        User.is_active == True
    ).order_by(
        VolunteerStats.total_points.desc().nullslast()
    ).limit(limit)
    
    result = await db.execute(query)
    rows = result.all()
    
    leaderboard = []
    for i, (user, stats) in enumerate(rows, 1):
        leaderboard.append({
            "rank": i,
            "user_id": user.id,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "parish": user.parish,
            "points": stats.total_points if stats else 0,
            "level": stats.level if stats else 1,
            "requests_completed": stats.requests_completed if stats else 0,
            "badges": stats.badges.split(',') if stats and stats.badges else []
        })
    
    return {"leaderboard": leaderboard}


@router.get("/api/leaderboard/parish-stats")
async def get_parish_stats(db: AsyncSession = Depends(get_db)):
    """Get volunteer stats by parish"""
    from models import User
    from sqlalchemy import select, func
    
    query = select(
        User.parish,
        func.count(User.id).label('volunteer_count')
    ).where(
        User.role == 'volunteer',
        User.is_active == True,
        User.parish.isnot(None)
    ).group_by(User.parish).order_by(func.count(User.id).desc())
    
    result = await db.execute(query)
    rows = result.all()
    
    parish_stats = [
        {"parish": row.parish, "volunteer_count": row.volunteer_count}
        for row in rows
    ]
    
    return {"parish_stats": parish_stats}


@router.get("/api/volunteers")
async def get_volunteers(
    limit: int = 20,
    parish: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Get list of active volunteers"""
    from models import User, BackgroundCheck
    from sqlalchemy import select, outerjoin
    
    query = select(User, BackgroundCheck).outerjoin(
        BackgroundCheck, User.id == BackgroundCheck.user_id
    ).where(
        User.role == 'volunteer',
        User.is_active == True
    )
    
    if parish:
        query = query.where(User.parish == parish)
    
    query = query.limit(limit)
    
    result = await db.execute(query)
    rows = result.all()
    
    volunteers = []
    for user, bg_check in rows:
        volunteers.append({
            "id": user.id,
            "name": user.name,
            "avatar_url": user.avatar_url,
            "parish": user.parish,
            "is_verified": bg_check.status == 'approved' if bg_check else False,
            "created_at": user.created_at.isoformat() if user.created_at else None
        })
    
    return {"volunteers": volunteers}
