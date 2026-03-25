# Jamaica Care Platform - PRD

## Original Problem Statement
Platform connecting people with disabilities to support and volunteers across Jamaica's 14 parishes.

## Architecture & Tech Stack
- **Frontend**: Angular 21 + Tailwind CSS (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy + Supabase (PostgreSQL)
- **AI Chat**: OpenAI gpt-4o-mini (Emergent LLM Key)
- **Payments**: PayPal + Stripe
- **Auth**: JWT + Google OAuth (Emergent Auth) + Facebook
- **Maps**: Google Maps API
- **Email**: SendGrid (pending proper API key)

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
- [x] Google OAuth + Facebook social login
- [x] Contact form with Jamaican theme
- [x] SendGrid email integration
- [x] Real-time Volunteer Location Tracking
- [x] Volunteer request acceptance/decline/complete functionality

### Latest Session Updates
1. **Contact Page** - Added Jamaican volunteer helping theme background with community image
2. **Profile Page** - Added `capture='user'` for mobile camera access on iOS/Android
3. **Volunteer Dashboard** - Stats cards, "My Accepted Requests" section with Mark Complete/Cancel
4. **Social Login** - Added session_id preservation in main.ts for callback reliability

## Prioritized Backlog

### P0 - Critical (User Feedback)
- [ ] Social login still redirecting after authentication - needs real user testing
- [ ] SendGrid proper API key (starts with SG.)
- [ ] WiPay Caribbean payment gateway

### P1 - Enhancements
- [ ] Improve social login callback handling further if issues persist

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key

## Next Tasks
1. User to test social login with real Google account
2. User to provide SendGrid API key
3. User to provide WiPay credentials
