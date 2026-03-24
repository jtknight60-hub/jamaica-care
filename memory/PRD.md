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

## User Personas
1. **Users with disabilities** - Request help, manage their requests
2. **Volunteers** - Offer help, earn badges/points
3. **Admins** - Manage platform, users, analytics

## Core Requirements (Static)
- User registration/login (email + Google OAuth + Facebook)
- Help request creation and management
- Volunteer matching by parish
- Real-time notifications (WebSocket)
- Leaderboard & gamification
- Payment processing (subscriptions + donations)
- Live map showing activity across parishes

## What's Been Implemented (March 2026)
### Completed
- [x] Profile pictures & avatar upload with image cropping
- [x] Parish-based volunteer matching (14 Jamaica parishes)
- [x] Volunteer verification badges
- [x] Legal pages (Terms, Privacy, Disclaimers)
- [x] Real-time notifications (WebSocket)
- [x] Leaderboard & gamification
- [x] PWA (installable mobile app)
- [x] Live map with Google Maps API (all parishes visible)
- [x] Admin dashboard & analytics
- [x] AI chatbot
- [x] PayPal & Stripe payments/donations
- [x] Google OAuth + Email auth
- [x] Facebook social login option (UI ready)
- [x] Contact form
- [x] SendGrid email integration (welcome, password reset, notifications)
- [x] Social login improvements (retry logic, better error handling)

### Session Updates (Current)
- [x] Removed Apple & Twitter from social login (only Google & Facebook now)
- [x] Replaced custom SVG map with real Google Maps API
- [x] Google Maps shows Jamaica with all 14 parishes
- [x] Fixed Angular ExpressionChangedAfterItHasBeenCheckedError
- [x] Social login callback improvements

## Prioritized Backlog

### P0 - Critical (User Reported)
- [ ] Social login bug fix - Test in production with real Google account
- [ ] Verify SendGrid emails are sending (need proper API key starting with SG.)

### P1 - Next Up
- [ ] WiPay Caribbean payment gateway (Jamaican payment)
- [ ] Facebook OAuth integration (backend)

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)
- [ ] Enhanced email notifications
- [ ] Profile photo cropping improvements

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key

## Next Tasks
1. Get proper SendGrid API key from user
2. Get WiPay credentials and integrate
3. Test social login with real Google account
4. Consider session timeout improvements
