"""
Security Middleware and Utilities for Jamaica Care
Provides protection against common web attacks:
- Rate limiting
- SQL injection prevention (via SQLAlchemy)
- XSS protection
- CSRF protection
- Input validation
- Secure headers
"""

import re
import time
import hashlib
from typing import Dict, Optional, Callable
from collections import defaultdict
from functools import wraps
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import bleach
import html

# ============================================
# RATE LIMITING
# ============================================

class RateLimiter:
    """
    Token bucket rate limiter for API protection
    """
    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        
    def is_allowed(self, key: str, max_requests: int = 100, window_seconds: int = 60) -> bool:
        """Check if request is allowed based on rate limit"""
        now = time.time()
        window_start = now - window_seconds
        
        # Clean old requests
        self.requests[key] = [t for t in self.requests[key] if t > window_start]
        
        if len(self.requests[key]) >= max_requests:
            return False
        
        self.requests[key].append(now)
        return True
    
    def get_remaining(self, key: str, max_requests: int = 100, window_seconds: int = 60) -> int:
        """Get remaining requests in window"""
        now = time.time()
        window_start = now - window_seconds
        self.requests[key] = [t for t in self.requests[key] if t > window_start]
        return max(0, max_requests - len(self.requests[key]))

# Global rate limiter instance
rate_limiter = RateLimiter()

# Rate limit configurations per endpoint type
RATE_LIMITS = {
    'auth': {'max_requests': 10, 'window': 60},      # 10 auth attempts per minute
    'api': {'max_requests': 100, 'window': 60},      # 100 API calls per minute
    'sensitive': {'max_requests': 5, 'window': 60},  # 5 sensitive ops per minute
    'websocket': {'max_requests': 50, 'window': 60}, # 50 WS connections per minute
}

def get_client_ip(request: Request) -> str:
    """Extract client IP from request, handling proxies"""
    forwarded = request.headers.get('x-forwarded-for')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.client.host if request.client else 'unknown'

def rate_limit_key(request: Request, endpoint_type: str = 'api') -> str:
    """Generate rate limit key from request"""
    ip = get_client_ip(request)
    return f"{endpoint_type}:{ip}"

async def check_rate_limit(request: Request, endpoint_type: str = 'api'):
    """Check rate limit for request, raise HTTPException if exceeded"""
    key = rate_limit_key(request, endpoint_type)
    config = RATE_LIMITS.get(endpoint_type, RATE_LIMITS['api'])
    
    if not rate_limiter.is_allowed(key, config['max_requests'], config['window']):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(config['window'])}
        )

# ============================================
# INPUT SANITIZATION
# ============================================

def sanitize_html(text: str) -> str:
    """Remove all HTML tags and sanitize input"""
    if not text:
        return text
    # Use bleach to clean HTML
    return bleach.clean(text, tags=[], strip=True)

def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS and injection"""
    if not text:
        return text
    # HTML escape
    text = html.escape(text)
    # Remove potential SQL injection patterns
    dangerous_patterns = [
        r'(\-\-)',           # SQL comments
        r'(;)',              # Statement terminators (be careful with this)
        r'(/\*)',            # Block comments
        r'(\*/)',
        r'(xp_)',            # Extended procedures
        r'(sp_)',            # Stored procedures
        r'(0x[0-9a-fA-F]+)', # Hex encoding
    ]
    for pattern in dangerous_patterns:
        text = re.sub(pattern, '', text)
    return text.strip()

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_uuid(uuid_string: str) -> bool:
    """Validate UUID format"""
    pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    return bool(re.match(pattern, uuid_string.lower()))

def validate_phone(phone: str) -> bool:
    """Validate phone number (basic format)"""
    # Remove spaces, dashes, parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    # Should be 10-15 digits, optionally starting with +
    return bool(re.match(r'^\+?[0-9]{10,15}$', cleaned))

# ============================================
# PASSWORD SECURITY
# ============================================

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength
    Returns (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    return True, ""

def hash_token(token: str) -> str:
    """Hash sensitive tokens for storage"""
    return hashlib.sha256(token.encode()).hexdigest()

# ============================================
# SECURITY HEADERS
# ============================================

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://maps.googleapis.com https://maps.gstatic.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https: blob:; connect-src 'self' https: wss:; frame-ancestors 'none';",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(self)",
}

async def add_security_headers(request: Request, call_next):
    """Middleware to add security headers to all responses"""
    response = await call_next(request)
    for header, value in SECURITY_HEADERS.items():
        response.headers[header] = value
    return response

# ============================================
# REQUEST VALIDATION
# ============================================

MAX_REQUEST_SIZE = 10 * 1024 * 1024  # 10MB max request size

async def validate_request_size(request: Request):
    """Validate request body size"""
    content_length = request.headers.get('content-length')
    if content_length and int(content_length) > MAX_REQUEST_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Request body too large"
        )

# ============================================
# LOGGING & AUDIT
# ============================================

def log_security_event(event_type: str, request: Request, details: dict = None):
    """Log security-related events for audit"""
    import logging
    logger = logging.getLogger('security')
    
    log_data = {
        'event': event_type,
        'ip': get_client_ip(request),
        'path': request.url.path,
        'method': request.method,
        'user_agent': request.headers.get('user-agent', 'unknown'),
        'details': details or {}
    }
    
    logger.warning(f"SECURITY_EVENT: {log_data}")

# ============================================
# BRUTE FORCE PROTECTION
# ============================================

class BruteForceProtection:
    """Track and block brute force attempts"""
    def __init__(self):
        self.failed_attempts: Dict[str, list] = defaultdict(list)
        self.blocked_until: Dict[str, float] = {}
    
    def record_failure(self, key: str):
        """Record a failed attempt"""
        now = time.time()
        # Clean old attempts (older than 15 minutes)
        self.failed_attempts[key] = [t for t in self.failed_attempts[key] if t > now - 900]
        self.failed_attempts[key].append(now)
        
        # Block after 5 failures in 15 minutes
        if len(self.failed_attempts[key]) >= 5:
            self.blocked_until[key] = now + 300  # Block for 5 minutes
    
    def is_blocked(self, key: str) -> bool:
        """Check if key is currently blocked"""
        if key in self.blocked_until:
            if time.time() < self.blocked_until[key]:
                return True
            del self.blocked_until[key]
        return False
    
    def clear(self, key: str):
        """Clear failed attempts on successful login"""
        self.failed_attempts.pop(key, None)
        self.blocked_until.pop(key, None)

brute_force_protection = BruteForceProtection()
