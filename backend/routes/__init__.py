"""
Routes package - exports all routers
"""
from .auth import router as auth_router
from .users import router as users_router
from .requests import router as requests_router
from .offers import router as offers_router
from .messages import router as messages_router
from .volunteers import router as volunteers_router
from .reviews import router as reviews_router
from .admin import router as admin_router
from .misc import router as misc_router
from .chat import router as chat_router
from .notifications import router as notifications_router
from .payments import router as payments_router
from .push_sos import router as push_sos_router
from .reports import router as reports_router
from .referrals import router as referrals_router
from .premium import router as premium_router

__all__ = [
    'auth_router',
    'users_router', 
    'requests_router',
    'offers_router',
    'messages_router',
    'volunteers_router',
    'reviews_router',
    'admin_router',
    'misc_router',
    'chat_router',
    'notifications_router',
    'payments_router',
    'push_sos_router',
    'reports_router',
    'referrals_router',
    'premium_router'
]
