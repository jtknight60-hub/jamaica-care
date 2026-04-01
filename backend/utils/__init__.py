"""
Utility functions for the backend
"""
import jwt
import math
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Header, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# Load environment variables - ensure we find the .env file
try:
    from dotenv import load_dotenv
    # Try multiple paths to find .env
    possible_paths = [
        Path(__file__).parent.parent / '.env',  # /app/backend/utils/../.env
        Path(__file__).parent.parent.parent / 'backend' / '.env',  # /app/backend/.env from deep path
        Path('/app/backend/.env'),  # Absolute path
    ]
    for env_path in possible_paths:
        if env_path.exists():
            load_dotenv(env_path)
            break
except ImportError:
    pass

from database import get_db
from models import User

# Try JWT_SECRET first, then SECRET_KEY as fallback
SECRET_KEY = os.environ.get('JWT_SECRET') or os.environ.get('SECRET_KEY', 'your-secret-key-here')
ALGORITHM = "HS256"


def create_token(user_id: str, role: str) -> str:
    """Create a JWT token for a user"""
    payload = {
        'sub': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> dict:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(authorization: Optional[str] = Header(None), db: AsyncSession = Depends(get_db)) -> User:
    """Get the current authenticated user from the JWT token"""
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.split(' ')[1]
    payload = verify_token(token)
    
    result = await db.execute(select(User).where(User.id == payload['sub']))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user


async def get_optional_user(authorization: Optional[str] = Header(None), db: AsyncSession = Depends(get_db)) -> Optional[User]:
    """Get the current user if authenticated, otherwise return None"""
    if not authorization or not authorization.startswith('Bearer '):
        return None
    
    try:
        token = authorization.split(' ')[1]
        payload = verify_token(token)
        result = await db.execute(select(User).where(User.id == payload['sub']))
        return result.scalar_one_or_none()
    except:
        return None


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula (returns km)"""
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def role_required(allowed_roles: list):
    """Decorator factory to check if user has required role"""
    async def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return role_checker
