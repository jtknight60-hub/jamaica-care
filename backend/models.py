import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Float, Text, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())

def utc_now():
    return datetime.utcnow()

# Payment Plans
PAYMENT_PLANS = {
    'premium_monthly': {'name': 'Premium Monthly', 'amount': 75.00, 'currency': 'usd', 'interval': 'month'},
    'premium_yearly': {'name': 'Premium Yearly', 'amount': 750.00, 'currency': 'usd', 'interval': 'year'},
    'featured_request': {'name': 'Featured Request', 'amount': 15.00, 'currency': 'usd', 'interval': 'one_time'},
    'donation_small': {'name': 'Small Donation', 'amount': 5.00, 'currency': 'usd', 'interval': 'one_time'},
    'donation_medium': {'name': 'Medium Donation', 'amount': 25.00, 'currency': 'usd', 'interval': 'one_time'},
    'donation_large': {'name': 'Large Donation', 'amount': 50.00, 'currency': 'usd', 'interval': 'one_time'},
}

TRANSACTION_FEE_PERCENT = 5.0  # 5% fee on completed requests

# Volunteer Skills
VOLUNTEER_SKILLS = [
    {'id': 'medical', 'name': 'Medical/Healthcare', 'icon': 'fa-heartbeat', 'description': 'First aid, nursing, medical assistance'},
    {'id': 'transportation', 'name': 'Transportation', 'icon': 'fa-car', 'description': 'Driving, pickup/delivery services'},
    {'id': 'education', 'name': 'Education/Tutoring', 'icon': 'fa-graduation-cap', 'description': 'Teaching, mentoring, academic support'},
    {'id': 'construction', 'name': 'Construction/Repairs', 'icon': 'fa-hammer', 'description': 'Building, home repairs, maintenance'},
    {'id': 'technology', 'name': 'Technology/IT', 'icon': 'fa-laptop', 'description': 'Computer help, tech support, digital literacy'},
    {'id': 'cooking', 'name': 'Cooking/Meal Prep', 'icon': 'fa-utensils', 'description': 'Meal preparation, nutrition assistance'},
    {'id': 'childcare', 'name': 'Childcare', 'icon': 'fa-baby', 'description': 'Babysitting, youth mentoring'},
    {'id': 'eldercare', 'name': 'Elder Care', 'icon': 'fa-user-friends', 'description': 'Senior assistance, companionship'},
    {'id': 'administrative', 'name': 'Administrative', 'icon': 'fa-file-alt', 'description': 'Paperwork, form filling, office tasks'},
    {'id': 'counseling', 'name': 'Counseling/Support', 'icon': 'fa-comments', 'description': 'Emotional support, crisis counseling'},
    {'id': 'translation', 'name': 'Translation', 'icon': 'fa-language', 'description': 'Language interpretation, document translation'},
    {'id': 'legal', 'name': 'Legal Assistance', 'icon': 'fa-balance-scale', 'description': 'Legal advice, advocacy support'},
    {'id': 'shopping', 'name': 'Shopping/Errands', 'icon': 'fa-shopping-cart', 'description': 'Grocery shopping, running errands'},
    {'id': 'gardening', 'name': 'Gardening/Landscaping', 'icon': 'fa-leaf', 'description': 'Yard work, gardening, plant care'},
    {'id': 'cleaning', 'name': 'Cleaning/Organizing', 'icon': 'fa-broom', 'description': 'House cleaning, decluttering, organizing'},
]

# Request Categories
REQUEST_CATEGORIES = [
    {'id': 'medical', 'name': 'Medical Assistance', 'icon': 'fa-heartbeat', 'color': '#ef4444'},
    {'id': 'transport', 'name': 'Transportation', 'icon': 'fa-car', 'color': '#3b82f6'},
    {'id': 'shopping', 'name': 'Shopping & Errands', 'icon': 'fa-shopping-cart', 'color': '#10b981'},
    {'id': 'companionship', 'name': 'Companionship', 'icon': 'fa-users', 'color': '#8b5cf6'},
    {'id': 'household', 'name': 'Household Help', 'icon': 'fa-home', 'color': '#f59e0b'},
    {'id': 'financial', 'name': 'Financial Support', 'icon': 'fa-hand-holding-usd', 'color': '#06b6d4'},
    {'id': 'education', 'name': 'Education & Training', 'icon': 'fa-graduation-cap', 'color': '#ec4899'},
    {'id': 'other', 'name': 'Other', 'icon': 'fa-ellipsis-h', 'color': '#64748b'},
]

# Urgency Levels
URGENCY_LEVELS = [
    {'id': 'low', 'name': 'Low Priority', 'description': 'Can wait a few days', 'color': '#22c55e'},
    {'id': 'medium', 'name': 'Medium Priority', 'description': 'Within 24-48 hours', 'color': '#eab308'},
    {'id': 'high', 'name': 'High Priority', 'description': 'Needed today', 'color': '#f97316'},
    {'id': 'critical', 'name': 'Critical/Emergency', 'description': 'Immediate assistance needed', 'color': '#ef4444'},
]

# Jamaica Parishes
JAMAICA_PARISHES = [
    {'id': 'kingston', 'name': 'Kingston', 'region': 'Surrey'},
    {'id': 'st_andrew', 'name': 'St. Andrew', 'region': 'Surrey'},
    {'id': 'st_thomas', 'name': 'St. Thomas', 'region': 'Surrey'},
    {'id': 'portland', 'name': 'Portland', 'region': 'Surrey'},
    {'id': 'st_mary', 'name': 'St. Mary', 'region': 'Middlesex'},
    {'id': 'st_ann', 'name': 'St. Ann', 'region': 'Middlesex'},
    {'id': 'trelawny', 'name': 'Trelawny', 'region': 'Cornwall'},
    {'id': 'st_james', 'name': 'St. James', 'region': 'Cornwall'},
    {'id': 'hanover', 'name': 'Hanover', 'region': 'Cornwall'},
    {'id': 'westmoreland', 'name': 'Westmoreland', 'region': 'Cornwall'},
    {'id': 'st_elizabeth', 'name': 'St. Elizabeth', 'region': 'Cornwall'},
    {'id': 'manchester', 'name': 'Manchester', 'region': 'Middlesex'},
    {'id': 'clarendon', 'name': 'Clarendon', 'region': 'Middlesex'},
    {'id': 'st_catherine', 'name': 'St. Catherine', 'region': 'Middlesex'},
]

class User(Base):
    __tablename__ = 'users'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(50), nullable=True)
    password = Column(String(255), nullable=True)
    role = Column(Enum('user', 'volunteer', 'admin', name='user_role'), default='user')
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)  # Email verification status
    provider = Column(String(50), nullable=True)
    provider_id = Column(String(255), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    parish = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    reset_token = Column(String(255), nullable=True)
    verification_token = Column(String(255), nullable=True)
    # Account lockout fields
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)
    # Language preference
    preferred_language = Column(String(10), default='en')  # en, jm (Jamaican Patois)
    # Volunteer skills (JSON array stored as TEXT)
    skills = Column(Text, default='[]')  # e.g., '["medical", "transportation", "education"]'
    # Notification preferences
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=True)
    sms_notifications = Column(Boolean, default=False)
    notify_new_requests = Column(Boolean, default=True)
    notify_volunteer_responses = Column(Boolean, default=True)
    notify_messages = Column(Boolean, default=True)
    notify_weekly_summary = Column(Boolean, default=False)
    # Training/Certificate
    training_completed = Column(Boolean, default=False)
    training_completed_at = Column(DateTime, nullable=True)
    certificate_sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    requests = relationship('Request', back_populates='user', cascade='all, delete-orphan')
    offers = relationship('Offer', back_populates='user', cascade='all, delete-orphan')
    subscriptions = relationship('Subscription', back_populates='user', cascade='all, delete-orphan')
    transactions = relationship('PaymentTransaction', back_populates='user', cascade='all, delete-orphan')

class Request(Base):
    __tablename__ = 'requests'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum('pending', 'accepted', 'completed', 'cancelled', name='request_status'), default='pending')
    is_featured = Column(Boolean, default=False)
    budget = Column(Float, nullable=True)
    parish = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    # New fields for categories and urgency
    category = Column(String(50), nullable=True)  # medical, transport, shopping, companionship, household, other
    urgency = Column(Enum('low', 'medium', 'high', 'critical', name='urgency_level'), default='medium')
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', back_populates='requests')
    offers = relationship('Offer', back_populates='request', cascade='all, delete-orphan')

class Offer(Base):
    __tablename__ = 'offers'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    message = Column(Text, nullable=True)
    status = Column(Enum('pending', 'accepted', 'rejected', 'completed', name='offer_status'), default='pending')
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    request_id = Column(String(36), ForeignKey('requests.id', ondelete='CASCADE'), nullable=False, index=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', back_populates='offers')
    request = relationship('Request', back_populates='offers')

class ChatMessage(Base):
    __tablename__ = 'chat_messages'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    session_id = Column(String(255), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now)

class Subscription(Base):
    __tablename__ = 'subscriptions'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    plan_id = Column(String(50), nullable=False)
    status = Column(Enum('active', 'cancelled', 'expired', 'pending', name='subscription_status'), default='pending')
    payment_provider = Column(String(20), nullable=False)  # stripe, paypal
    provider_subscription_id = Column(String(255), nullable=True)
    current_period_start = Column(DateTime, nullable=True)
    current_period_end = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', back_populates='subscriptions')

class PaymentTransaction(Base):
    __tablename__ = 'payment_transactions'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default='usd')
    payment_type = Column(String(50), nullable=False)  # subscription, donation, featured, transaction_fee
    payment_provider = Column(String(20), nullable=False)  # stripe, paypal
    session_id = Column(String(255), nullable=True, index=True)
    payment_id = Column(String(255), nullable=True)
    status = Column(Enum('initiated', 'pending', 'completed', 'failed', 'refunded', name='payment_status'), default='initiated')
    extra_data = Column(Text, nullable=True)
    request_id = Column(String(36), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', back_populates='transactions')

class Donation(Base):
    __tablename__ = 'donations'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    donor_name = Column(String(255), nullable=True)
    donor_email = Column(String(255), nullable=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default='USD')
    message = Column(Text, nullable=True)
    is_anonymous = Column(Boolean, default=False)
    payment_provider = Column(String(20), nullable=True)  # stripe, paypal
    payment_intent_id = Column(String(255), nullable=True)
    payment_transaction_id = Column(String(36), nullable=True)
    status = Column(Enum('pending', 'completed', 'failed', 'refunded', name='donation_status'), default='pending')
    created_at = Column(DateTime, default=utc_now)


# ============== NOTIFICATIONS ==============
class Notification(Base):
    __tablename__ = 'notifications'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    type = Column(String(50), nullable=False)  # offer_received, offer_accepted, request_completed, etc.
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    data = Column(Text, nullable=True)  # JSON data for additional context
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    
    user = relationship('User', backref='notifications')

# Gamification - Volunteer Points and Badges
class VolunteerStats(Base):
    __tablename__ = 'volunteer_stats'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    total_points = Column(Integer, default=0)
    requests_completed = Column(Integer, default=0)
    requests_accepted = Column(Integer, default=0)
    current_streak = Column(Integer, default=0)  # Days in a row helping
    longest_streak = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(Text, nullable=True)  # JSON array of badge IDs
    last_activity = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

# Point values for gamification
POINT_VALUES = {
    'offer_accepted': 10,
    'request_completed': 25,
    'first_help': 50,
    'verified_volunteer': 100,
    'streak_7_days': 75,
    'streak_30_days': 200,
    'helped_10': 150,
    'helped_50': 500,
    'helped_100': 1000,
}

# Badge definitions
BADGES = {
    'first_helper': {'name': 'First Helper', 'description': 'Completed your first help request', 'icon': 'fa-hand-holding-heart', 'points_required': 0},
    'verified': {'name': 'Verified Volunteer', 'description': 'Completed volunteer training', 'icon': 'fa-certificate', 'points_required': 0},
    'helper_10': {'name': 'Helping Hand', 'description': 'Helped 10 people', 'icon': 'fa-hands-helping', 'points_required': 0},
    'helper_50': {'name': 'Community Champion', 'description': 'Helped 50 people', 'icon': 'fa-trophy', 'points_required': 0},
    'helper_100': {'name': 'Jamaica Hero', 'description': 'Helped 100 people', 'icon': 'fa-star', 'points_required': 0},
    'streak_7': {'name': 'Weekly Warrior', 'description': '7-day helping streak', 'icon': 'fa-fire', 'points_required': 0},
    'streak_30': {'name': 'Monthly Marvel', 'description': '30-day helping streak', 'icon': 'fa-medal', 'points_required': 0},
    'parish_hero': {'name': 'Parish Hero', 'description': 'Top volunteer in your parish', 'icon': 'fa-map-marker-alt', 'points_required': 0},
    'level_5': {'name': 'Rising Star', 'description': 'Reached Level 5', 'icon': 'fa-arrow-up', 'points_required': 500},
    'level_10': {'name': 'Superstar', 'description': 'Reached Level 10', 'icon': 'fa-gem', 'points_required': 1500},
}

# Level thresholds
LEVEL_THRESHOLDS = [0, 100, 250, 500, 800, 1200, 1700, 2300, 3000, 4000, 5000]

# Volunteer Location Tracking Model
class VolunteerLocation(Base):
    __tablename__ = 'volunteer_locations'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    accuracy = Column(Float, nullable=True)  # GPS accuracy in meters
    is_active = Column(Boolean, default=False)  # Whether volunteer is currently sharing location
    last_updated = Column(DateTime, default=utc_now, onupdate=utc_now)
    created_at = Column(DateTime, default=utc_now)
    
    # Alias for compatibility with frontend
    @property
    def is_sharing(self):
        return self.is_active
    
    @is_sharing.setter
    def is_sharing(self, value):
        self.is_active = value
    
    user = relationship('User', backref='location_history')

# Review System - Users and Volunteers can review each other
class Review(Base):
    __tablename__ = 'reviews'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    reviewer_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    reviewee_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    request_id = Column(String(36), ForeignKey('requests.id', ondelete='SET NULL'), nullable=True)
    rating = Column(Integer, nullable=False)  # 1-5 stars
    comment = Column(Text, nullable=True)
    review_type = Column(Enum('user_to_volunteer', 'volunteer_to_user', name='review_type'), nullable=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    reviewer = relationship('User', foreign_keys=[reviewer_id], backref='reviews_given')
    reviewee = relationship('User', foreign_keys=[reviewee_id], backref='reviews_received')



# ============== IN-APP MESSAGING ==============
class Conversation(Base):
    __tablename__ = 'conversations'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    participant_1_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    participant_2_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    request_id = Column(String(36), ForeignKey('requests.id', ondelete='SET NULL'), nullable=True)
    last_message_at = Column(DateTime, default=utc_now)
    created_at = Column(DateTime, default=utc_now)
    
    participant_1 = relationship('User', foreign_keys=[participant_1_id])
    participant_2 = relationship('User', foreign_keys=[participant_2_id])
    messages = relationship('Message', back_populates='conversation', cascade='all, delete-orphan')

class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    conversation_id = Column(String(36), ForeignKey('conversations.id', ondelete='CASCADE'), nullable=False, index=True)
    sender_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    
    conversation = relationship('Conversation', back_populates='messages')
    sender = relationship('User')

# ============== VOLUNTEER AVAILABILITY CALENDAR ==============
class VolunteerAvailability(Base):
    __tablename__ = 'volunteer_availability'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    day_of_week = Column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    start_time = Column(String(5), nullable=False)  # HH:MM format
    end_time = Column(String(5), nullable=False)  # HH:MM format
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', backref='availability_schedule')

# ============== BACKGROUND CHECK ==============
class BackgroundCheck(Base):
    __tablename__ = 'background_checks'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    status = Column(Enum('pending', 'in_progress', 'approved', 'rejected', name='background_check_status'), default='pending')
    submitted_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    government_id_uploaded = Column(Boolean, default=False)
    police_record_uploaded = Column(Boolean, default=False)
    reference_1_name = Column(String(255), nullable=True)
    reference_1_phone = Column(String(50), nullable=True)
    reference_2_name = Column(String(255), nullable=True)
    reference_2_phone = Column(String(50), nullable=True)
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', backref='background_check')

# ============== EMAIL VERIFICATION ==============
class EmailVerification(Base):
    __tablename__ = 'email_verifications'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    token = Column(String(255), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    
    user = relationship('User', backref='email_verifications')


# ============== COMMUNITY STORIES ==============
class CommunityStory(Base):
    __tablename__ = 'community_stories'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50), default='general')  # volunteer, user, impact, awareness
    author_id = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    author_name = Column(String(255), nullable=True)
    is_approved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    author = relationship('User', backref='stories')


# ============== PARISH SPONSORSHIP ==============
class ParishSponsor(Base):
    __tablename__ = 'parish_sponsors'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    parish = Column(String(50), nullable=False)
    company_name = Column(String(255), nullable=False)
    company_logo_url = Column(String(500), nullable=True)
    amount = Column(Float, nullable=False)
    duration_months = Column(Integer, default=12)
    status = Column(Enum('pending', 'pending_payment', 'active', 'expired', 'rejected', name='sponsor_status'), default='pending')
    payment_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    expires_at = Column(DateTime, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    approved_by = Column(String(36), nullable=True)
    
    user = relationship('User', backref='sponsorships')


# ============== BUSINESS BADGES ==============
class BusinessBadge(Base):
    __tablename__ = 'business_badges'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    company_name = Column(String(255), nullable=False)
    company_website = Column(String(500), nullable=True)
    company_logo_url = Column(String(500), nullable=True)
    contact_name = Column(String(255), nullable=True)
    contact_email = Column(String(255), nullable=True)
    badge_type = Column(Enum('standard', 'gold', 'platinum', name='badge_type'), default='standard')
    status = Column(Enum('pending', 'verified', 'rejected', 'revoked', name='badge_status'), default='pending')
    applied_at = Column(DateTime, default=utc_now)
    verified_at = Column(DateTime, nullable=True)
    verified_by = Column(String(36), nullable=True)
    expires_at = Column(DateTime, nullable=True)
    admin_notes = Column(Text, nullable=True)
    
    user = relationship('User', backref='business_badge')


# ============== PUSH SUBSCRIPTIONS ==============
class PushSubscription(Base):
    __tablename__ = 'push_subscriptions'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    endpoint = Column(Text, nullable=False)
    p256dh_key = Column(String(255), nullable=False)
    auth_key = Column(String(255), nullable=False)
    expiration_time = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    user = relationship('User', backref='push_subscriptions')
