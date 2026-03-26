"""
Miscellaneous routes - translations, parishes, contact form, etc.
"""
from fastapi import APIRouter, HTTPException
from models import JAMAICA_PARISHES

router = APIRouter(tags=["Miscellaneous"])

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
