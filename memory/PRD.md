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

### Latest Session Updates (March 25, 2026)
1. **Login Error Messages Fixed** - Now properly displays "User not found" or "Invalid credentials" using catchError with ChangeDetectorRef
2. **Navbar Layout Fixed** - Search bar properly positioned, not pushed to far right
3. **User Dashboard Enhanced**:
   - "My Profile" button for quick access
   - "New Request" button with inline creation form
   - "My Recent Requests" section showing user's requests with title, status, created date
   - "Share Location" toggle for users (same as volunteers)
   - Delete request with single click (isDeleting flag prevents double clicks)
4. **Backend Endpoint Added** - `/api/user/location` for user location sharing
5. **Cleanup** - Removed duplicate AuthService and unused profile component

## Authentication Flow (Social Login)
1. User clicks 'Continue with Google' → redirects to auth.emergentagent.com
2. User authenticates with Google
3. Emergent Auth redirects to `/social-callback#session_id=<id>`
4. main.ts captures session_id before Angular processes route
5. SocialCallbackComponent retrieves session_id from sessionStorage
6. Frontend calls POST /api/auth/google/callback with session_id
7. Backend exchanges session_id with Emergent Auth for user info
8. JWT token returned, user redirected to dashboard

## Prioritized Backlog

### P0 - Critical
- [ ] Test social login with real Google account (flow is implemented correctly)
- [ ] SendGrid proper API key (starts with SG.)

### P1 - Enhancements
- [ ] WiPay Caribbean payment gateway (waiting for credentials)
- [ ] Performance optimization (target: 2.5s load time)

### P2 - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)

## API Keys Required
- SendGrid: Proper API key (starts with SG.)
- WiPay: Merchant ID + API Key

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123

## Key Files Modified This Session
- `/app/frontend/src/app/features/auth/login/login.ts` - Error handling with catchError
- `/app/frontend/src/app/features/auth/login/login.html` - Error message at top
- `/app/frontend/src/app/core/header/header.html` - Navbar restructured
- `/app/frontend/src/app/core/header/header.css` - Search bar width fixed
- `/app/frontend/src/app/features/user/user-dashboard/user-dashboard.ts` - Request management, location sharing
- `/app/frontend/src/app/features/user/user-dashboard/user-dashboard.html` - New UI features
- `/app/frontend/src/app/features/request/request.ts` - Delete with isDeleting flag
- `/app/backend/server.py` - Added /api/user/location endpoint
