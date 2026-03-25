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
- **Notifications**: Push Notifications (Web Push API), WebSockets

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
- [x] **PUSH NOTIFICATIONS: Backend service with Web Push API**
- [x] **PUSH NOTIFICATIONS: Frontend toggle in profile settings**
- [x] **PWA Install Banner: Fixed layout (centered, max-width 500px)**

### Latest Session (March 25, 2026)

**Security Fixes:**
- All 12 Supabase Security Advisor errors resolved
- RLS enabled on all 9 tables with role-based policies
- Security definer views removed
- Rate limiting: 10 auth/min, 100 api/min
- Brute force protection: 5 failures → 5 min block

**Push Notifications:**
- Backend endpoints: /api/push/subscribe, /api/push/unsubscribe, /api/push/test
- Frontend service: PushNotificationService with VAPID keys
- UI toggle component in profile settings
- Notification types: new_request, volunteer_response

**UI Fixes:**
- PWA Install banner now centered with max-width 500px
- Floating card style instead of full-width bottom bar

## Prioritized Backlog

### P0 - Critical
- [x] ~~Supabase Security Fixes~~ (COMPLETED)
- [x] ~~Push Notifications~~ (COMPLETED)
- [ ] Test social login with real Google account
- [ ] SendGrid proper API key (starts with SG.)

### P1 - Enhancements
- [ ] Performance optimization (target: 2.5s load time)
- [ ] WiPay Caribbean payment gateway (waiting for credentials)

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)

## Push Notification Events
- **new_request**: Sent to volunteers in parish when user creates help request
- **volunteer_response**: Sent to user when volunteer accepts/updates offer

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key
- VAPID keys (generated, stored in backend env)

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123
