# Jamaica Care Platform - PRD

## Original Problem Statement
Platform connecting people with disabilities to support and volunteers across Jamaica's 14 parishes.

## Architecture & Tech Stack
- **Frontend**: Angular 21 + Tailwind CSS (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy + Supabase (PostgreSQL)
- **AI Chat**: OpenAI gpt-4o-mini (Emergent LLM Key)
- **Payments**: PayPal + WiPay (Caribbean gateway - replacing Stripe)
- **Auth**: JWT + Direct Google OAuth + Direct Facebook OAuth (No Emergent Auth)
- **Maps**: Google Maps API (loaded on-demand)
- **Email**: SendGrid (requires sender verification)
- **Domain**: jamaica-care.com (for production)
- **Security**: RLS, Rate Limiting, Brute Force Protection, Account Lockout
- **Notifications**: Push Notifications (Web Push API), WebSockets

## Performance Metrics (Achieved)
- **Target**: 2.5 seconds
- **Actual DOM Content Loaded**: 1.66s ✅
- **Actual Full Page Load**: 2.35s ✅
- **First Contentful Paint**: 1.75s ✅
- **Initial Bundle**: 155KB (optimized from 300KB+)

## What's Been Implemented (March 2026)

### Core Features
- [x] Profile pictures & avatar upload with image cropper
- [x] Parish-based volunteer matching (14 Jamaica parishes)
- [x] Volunteer verification badges
- [x] Legal pages (Terms, Privacy, Disclaimers)
- [x] Real-time notifications (WebSocket)
- [x] Leaderboard & gamification
- [x] PWA (installable mobile app)
- [x] Live map with Google Maps API
- [x] Admin dashboard & analytics
- [x] AI chatbot
- [x] PayPal payments/donations
- [x] Google & Facebook OAuth social login
- [x] Contact form with Jamaican theme
- [x] SendGrid email integration (needs sender verification)
- [x] Real-time Volunteer Location Tracking
- [x] Review System (Users can review Volunteers and vice versa)

### Security Features
- [x] Row Level Security (RLS) policies for all 9 tables
- [x] Rate limiting on API endpoints
- [x] Brute force protection on login
- [x] Password strength validation
- [x] Input sanitization (XSS/SQL injection prevention)
- [x] **Account Lockout after 3 failed login attempts** (NEW)

### Recent Additions (March 26, 2026)
- [x] Replaced Stripe with WiPay (Caribbean payment gateway)
- [x] Dark Mode toggle (saves preference to localStorage)
- [x] Request Categories (Medical, Transport, Shopping, Companionship, Household, Financial, Education, Other)
- [x] Request Urgency Levels (Low, Medium, High, Critical)
- [x] Account lockout after 3 failed passwords (30-min lock, must reset password to unlock)

## Prioritized Backlog

### P0 - Critical (In Progress)
- [ ] **SendGrid Sender Verification** - Need to verify sender email or domain in SendGrid
- [ ] **E2E Review System Test** - Verify reviews save and display correctly
- [ ] **WiPay Integration** - Waiting for Merchant ID & API Key

### P1 - High Priority
- [ ] SMS Notifications (Twilio) - Alert users when volunteers respond
- [ ] Email Verification Flow - Verify user emails on signup
- [ ] In-App Messaging - Direct chat between users and volunteers

### P2 - Medium Priority
- [ ] Volunteer Availability Calendar
- [ ] Request History Export (PDF/CSV)
- [ ] Multi-language Support (English + Jamaican Patois)
- [ ] Volunteer Background Check Integration

### P3 - Future/Backlog
- [ ] Native mobile app (React Native/Flutter)
- [ ] Corporate Volunteer Programs
- [ ] Physical SOS button (IoT)
- [ ] Backend refactoring (server.py ~3900 lines, needs split into routers)

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test Admin**: admin@jamaicacare.com / admin123
- **Test User**: test_user_login@test.com / testpass123

## API Endpoints Added This Session
- GET /api/requests/categories - Get available request categories
- GET /api/requests/urgency-levels - Get urgency levels
- POST /api/requests (updated) - Now supports category and urgency fields

## SendGrid Configuration Required
To fix the 403 Forbidden error, verify sender in SendGrid:
1. Go to SendGrid → Settings → Sender Authentication
2. Either verify domain `jamaicacare.com` OR
3. Add Single Sender Identity with verified email

## Facebook App Configuration Required
Add these to your Facebook App:
1. **App Domains**: `jamaica-care.com`
2. **Valid OAuth Redirect URIs**: `https://jamaica-care.com/facebook-callback`

## Key Files Reference
- `/app/backend/server.py` - Main API (needs refactoring)
- `/app/backend/models.py` - Database models (User, Request, Review, etc.)
- `/app/backend/email_service.py` - SendGrid integration
- `/app/frontend/src/app/services/theme.service.ts` - Dark mode service
- `/app/frontend/src/app/features/request/` - Request form with categories & urgency
