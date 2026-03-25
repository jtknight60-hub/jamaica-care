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
2. **Volunteers** - Offer help, earn badges/points, share live location
3. **Admins** - Manage platform, users, analytics

## Core Requirements (Static)
- User registration/login (email + Google OAuth + Facebook)
- Help request creation and management
- Volunteer matching by parish
- Real-time notifications (WebSocket)
- Leaderboard & gamification
- Payment processing (subscriptions + donations)
- Live map showing activity across parishes
- Real-time volunteer location tracking

## What's Been Implemented (March 2026)

### Completed Features
- [x] Profile pictures & avatar upload with image cropping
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
- [x] Google OAuth + Email auth
- [x] Facebook social login option
- [x] Contact form
- [x] SendGrid email integration (welcome, password reset, notifications)
- [x] **Real-time Volunteer Location Tracking (NEW)**

### Real-time Volunteer Location Tracking Feature
- Backend APIs:
  - POST /api/volunteer/location - Update volunteer position
  - POST /api/volunteer/location/toggle - Toggle sharing on/off
  - GET /api/volunteer/location/status - Check sharing status
  - GET /api/map/live-volunteers - Get all active volunteer locations
  - GET /api/map/data - Enhanced with live_volunteers array
- Frontend:
  - LocationService for GPS tracking
  - Location Sharing control panel on Live Map
  - Live volunteer markers with pulsing animation
  - "Live Tracking" stat in stats bar
  - Toggle button for volunteers to start/stop sharing
- WebSocket broadcasting for real-time updates

## Prioritized Backlog

### P0 - Critical (User Requested)
- [ ] Social login bug - Test with real Google account
- [ ] Verify SendGrid emails (need proper API key starting with SG.)
- [ ] WiPay Caribbean payment gateway

### P1 - Enhancements
- [ ] Improve social login callback reliability
- [ ] Add volunteer distance/proximity indicator

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)
- [ ] Enhanced email notifications

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key (user working on getting these)

## Next Tasks
1. User to test social login with real Google account
2. User to provide proper SendGrid API key
3. User to provide WiPay credentials
4. Test volunteer location tracking in real browser with GPS
