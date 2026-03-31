"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel
from typing import Optional, List


# ============== AUTH SCHEMAS ==============
class UserRegister(BaseModel):
    name: str
    email: str
    password: str
    role: str = 'user'
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    phone: Optional[str] = None
    parish: Optional[str] = None
    avatar_url: Optional[str] = None
    is_verified: bool = False
    is_premium: bool = False

class TokenResponse(BaseModel):
    token: str
    user: UserResponse

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    password: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class GoogleCallbackRequest(BaseModel):
    code: str
    redirect_uri: str

class FacebookCallbackRequest(BaseModel):
    code: str
    redirect_uri: str


# ============== USER SCHEMAS ==============
class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    parish: Optional[str] = None
    avatar_url: Optional[str] = None

class UpdateRoleRequest(BaseModel):
    role: str

class NotificationPreferencesData(BaseModel):
    email_notifications: bool = True
    push_notifications: bool = True
    sms_notifications: bool = False
    notify_new_requests: bool = True
    notify_volunteer_responses: bool = True
    notify_messages: bool = True
    notify_weekly_summary: bool = False


# ============== REQUEST SCHEMAS ==============
class RequestCreate(BaseModel):
    title: str
    description: str
    budget: Optional[float] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    category: Optional[str] = None
    urgency: Optional[str] = 'medium'

class RequestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    budget: Optional[float] = None
    parish: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    category: Optional[str] = None
    urgency: Optional[str] = None


# ============== OFFER SCHEMAS ==============
class OfferCreate(BaseModel):
    request_id: str
    message: Optional[str] = None

class OfferUpdate(BaseModel):
    status: str


# ============== PAYMENT SCHEMAS ==============
class PaymentInitRequest(BaseModel):
    plan_id: str
    provider: str  # wipay, paypal
    origin_url: Optional[str] = None

class DonationRequest(BaseModel):
    amount: float
    provider: str
    donor_name: Optional[str] = None
    donor_email: Optional[str] = None
    message: Optional[str] = None
    is_anonymous: bool = False
    origin_url: Optional[str] = None

class FeatureRequestPayment(BaseModel):
    request_id: str
    provider: str
    origin_url: Optional[str] = None


# ============== MESSAGING SCHEMAS ==============
class MessageCreate(BaseModel):
    recipient_id: str
    content: str
    request_id: Optional[str] = None


# ============== VOLUNTEER SCHEMAS ==============
class AvailabilitySlot(BaseModel):
    day_of_week: int  # 0=Monday, 6=Sunday
    start_time: str  # HH:MM
    end_time: str  # HH:MM
    is_available: bool = True

class BackgroundCheckSubmit(BaseModel):
    government_id_uploaded: bool = False
    police_record_uploaded: bool = False
    reference_1_name: Optional[str] = None
    reference_1_phone: Optional[str] = None
    reference_2_name: Optional[str] = None
    reference_2_phone: Optional[str] = None

class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None

class LocationToggle(BaseModel):
    is_sharing: bool


# ============== REVIEW SCHEMAS ==============
class ReviewCreate(BaseModel):
    reviewee_id: str
    request_id: Optional[str] = None
    rating: int
    comment: Optional[str] = None


# ============== NOTIFICATION SCHEMAS ==============
class PushSubscriptionData(BaseModel):
    subscription: dict

class PushUnsubscribeData(BaseModel):
    endpoint: str


# ============== OTHER SCHEMAS ==============
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None

class ContactRequest(BaseModel):
    name: str
    email: str
    subject: str
    message: str
