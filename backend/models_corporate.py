"""
Corporate Volunteer Programs - Database Models
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, Integer, DateTime, ForeignKey, Enum, Float
from sqlalchemy.orm import relationship

from models import Base, generate_uuid, utc_now


# ============== CORPORATE MODELS ==============

class Company(Base):
    """Company/Organization for corporate volunteer programs"""
    __tablename__ = 'companies'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(50), nullable=True)
    website = Column(String(255), nullable=True)
    logo_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    industry = Column(String(100), nullable=True)
    size = Column(String(50), nullable=True)  # small, medium, large, enterprise
    address = Column(Text, nullable=True)
    parish = Column(String(50), nullable=True)
    
    # Verification
    status = Column(Enum('pending', 'verified', 'rejected', 'suspended', name='company_status'), default='pending')
    verified_at = Column(DateTime, nullable=True)
    verified_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Subscription
    plan_id = Column(String(36), ForeignKey('corporate_plans.id', ondelete='SET NULL'), nullable=True)
    plan_expires_at = Column(DateTime, nullable=True)
    
    # Stats (cached for performance)
    total_volunteer_hours = Column(Float, default=0)
    total_requests_helped = Column(Integer, default=0)
    total_members = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    # Relationships
    members = relationship('CompanyMember', back_populates='company', cascade='all, delete-orphan')
    invites = relationship('CompanyInvite', back_populates='company', cascade='all, delete-orphan')
    events = relationship('TeamEvent', back_populates='company', cascade='all, delete-orphan')
    plan = relationship('CorporatePlan', back_populates='companies')


class CompanyMember(Base):
    """Links users to companies"""
    __tablename__ = 'company_members'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    role = Column(Enum('admin', 'manager', 'member', name='company_member_role'), default='member')
    
    # Stats
    volunteer_hours = Column(Float, default=0)
    requests_helped = Column(Integer, default=0)
    
    joined_at = Column(DateTime, default=utc_now)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    company = relationship('Company', back_populates='members')
    user = relationship('User', backref='company_memberships')


class CompanyInvite(Base):
    """Invite codes for employees to join company"""
    __tablename__ = 'company_invites'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    code = Column(String(20), nullable=False, unique=True, index=True)
    email = Column(String(255), nullable=True)  # If invite is for specific email
    
    max_uses = Column(Integer, default=1)  # 0 = unlimited
    uses = Column(Integer, default=0)
    expires_at = Column(DateTime, nullable=True)
    
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    
    # Relationships
    company = relationship('Company', back_populates='invites')


class TeamEvent(Base):
    """Group volunteer events organized by companies"""
    __tablename__ = 'team_events'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_date = Column(DateTime, nullable=False)
    duration_hours = Column(Float, default=2)
    location = Column(String(255), nullable=True)
    parish = Column(String(50), nullable=True)
    max_participants = Column(Integer, default=0)  # 0 = unlimited
    
    # Categories from help requests
    category = Column(String(50), nullable=True)
    
    status = Column(Enum('upcoming', 'in_progress', 'completed', 'cancelled', name='team_event_status'), default='upcoming')
    
    created_by = Column(String(36), ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)
    
    # Relationships
    company = relationship('Company', back_populates='events')
    participants = relationship('TeamEventParticipant', back_populates='event', cascade='all, delete-orphan')


class TeamEventParticipant(Base):
    """Participants in team events"""
    __tablename__ = 'team_event_participants'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    event_id = Column(String(36), ForeignKey('team_events.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    status = Column(Enum('registered', 'attended', 'no_show', 'cancelled', name='participant_status'), default='registered')
    hours_logged = Column(Float, default=0)
    
    registered_at = Column(DateTime, default=utc_now)
    
    # Relationships
    event = relationship('TeamEvent', back_populates='participants')
    user = relationship('User', backref='team_event_participations')


class CorporatePlan(Base):
    """Corporate pricing plans"""
    __tablename__ = 'corporate_plans'
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Pricing
    price_monthly = Column(Float, nullable=False)
    price_yearly = Column(Float, nullable=True)  # Discounted yearly
    currency = Column(String(3), default='JMD')
    
    # Limits
    max_members = Column(Integer, default=10)  # 0 = unlimited
    max_events_per_month = Column(Integer, default=5)
    max_invites_per_month = Column(Integer, default=20)
    
    # Features
    features = Column(Text, nullable=True)  # JSON array of features
    has_csr_reports = Column(Boolean, default=False)
    has_custom_branding = Column(Boolean, default=False)
    has_api_access = Column(Boolean, default=False)
    has_dedicated_support = Column(Boolean, default=False)
    
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=utc_now)
    
    # Relationships
    companies = relationship('Company', back_populates='plan')
