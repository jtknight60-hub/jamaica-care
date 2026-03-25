# Jamaica Care Platform - PRD

## Original Problem Statement
Platform connecting people with disabilities to support and volunteers across Jamaica's 14 parishes.

## Architecture & Tech Stack
- **Frontend**: Angular 21 + Tailwind CSS (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy + Supabase (PostgreSQL)
- **AI Chat**: OpenAI gpt-4o-mini (Emergent LLM Key)
- **Payments**: PayPal + Stripe
- **Auth**: JWT + Google OAuth (Emergent Auth)
- **Maps**: Google Maps API
- **Email**: SendGrid (pending proper API key)
- **Domain**: jamaica-care.com (for production)
- **Security**: RLS, Rate Limiting, Brute Force Protection

## What's Been Implemented (March 2026)

### Completed Features
- [x] Profile pictures & avatar upload with image cropper (mobile camera support)
- [x] Parish-based volunteer matching (14 Jamaica parishes)
- [x] Volunteer verification badges
- [x] Legal pages (Terms, Privacy, Disclaimers)
- [x] Real-time notifications (WebSocket)
- [x] Leaderboard & gamification
- [x] PWA (installable mobile app)
- [x] Live map with Google Maps API
- [x] Admin dashboard & analytics
- [x] AI chatbot
- [x] PayPal & Stripe payments/donations
- [x] Google OAuth social login (consolidated AuthService)
- [x] Contact form with Jamaican theme
- [x] SendGrid email integration
- [x] Real-time Volunteer Location Tracking
- [x] Volunteer request acceptance/decline/complete functionality
- [x] Admin registration blocked (only User/Volunteer allowed via signup)
- [x] Ultimate admin account created (jamaicacare8@gmail.com)
- [x] Compact/centered layout for all pages
- [x] **SECURITY: Row Level Security (RLS) policies for all 9 tables**
- [x] **SECURITY: Rate limiting on API endpoints**
- [x] **SECURITY: Brute force protection on login**
- [x] **SECURITY: Password strength validation**
- [x] **SECURITY: Input sanitization (XSS/SQL injection prevention)**

### Security Session Updates (March 25, 2026)
**12 Supabase Security Errors Fixed:**

1. **RLS Enabled on 9 Tables:**
   - users, requests, offers, chat_messages, subscriptions
   - payment_transactions, donations, volunteer_locations, volunteer_stats

2. **Sensitive Columns Protected:**
   - users: password, tokens hidden
   - payment_transactions: restricted to owner
   - chat_messages: restricted to session owner

3. **Backend Security Hardening:**
   - Rate Limiting: 10 auth/min, 100 api/min
   - Brute Force: 5 failed attempts → 5 min block
   - Password Requirements: 8+ chars, upper, lower, number, special
   - Security Headers: X-Frame-Options, CSP, HSTS, etc.
   - Input Sanitization: bleach library for XSS prevention
   - Security Logging: All auth events logged

## How to Apply Database Security Fix

**Run in Supabase SQL Editor:**
```
/app/backend/migrations/security_rls_policies.sql
```

Then click "Rerun linter" in Security Advisor to verify.

## Prioritized Backlog

### P0 - Critical
- [x] ~~Supabase Security Fixes~~ (COMPLETED)
- [ ] Test social login with real Google account
- [ ] SendGrid proper API key (starts with SG.)

### P1 - Enhancements
- [ ] Push notifications for users and volunteers
- [ ] Performance optimization (target: 2.5s load time)
- [ ] WiPay Caribbean payment gateway (waiting for credentials)

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123

## Security Files Created
- `/app/backend/security.py` - Rate limiting, brute force, input sanitization
- `/app/backend/migrations/security_rls_policies.sql` - Database RLS policies
- `/app/backend/SECURITY_FIX_README.md` - Security documentation
