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
- **Email**: SendGrid (WORKING - using noreply@jamaica-care.com)
- **Domain**: jamaica-care.com (for production)
- **Security**: RLS, Rate Limiting, Brute Force Protection, Account Lockout
- **Notifications**: Push Notifications (Web Push API), WebSockets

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
- [x] **SendGrid email integration (WORKING)**
- [x] Real-time Volunteer Location Tracking
- [x] Review System (Users can review Volunteers and vice versa)

### Security Features
- [x] Row Level Security (RLS) policies for all 9 tables
- [x] Rate limiting on API endpoints
- [x] Brute force protection on login
- [x] Password strength validation
- [x] Input sanitization (XSS/SQL injection prevention)
- [x] **Account Lockout after 3 failed login attempts** (30-min lock, must reset to unlock)

### NEW Features Added (March 26, 2026)
- [x] **Stripe → WiPay Migration** - Caribbean payment gateway
- [x] **Dark Mode Toggle** - Saves preference to localStorage, full CSS support
- [x] **Request Categories** - 8 categories (Medical, Transport, Shopping, Companionship, Household, Financial, Education, Other)
- [x] **Request Urgency Levels** - 4 levels (Low, Medium, High, Critical)
- [x] **In-App Messaging** - Direct chat between users and volunteers with email notifications
- [x] **Volunteer Availability Calendar** - Weekly schedule management
- [x] **Request History Export** - CSV and JSON export
- [x] **Multi-language Support** - English + Jamaican Patois (🇬🇧/🇯🇲 toggle)
- [x] **Volunteer Background Check** - Document upload, references, admin approval workflow
- [x] **Email Verification Flow** - Verification email on signup with 24-hour expiry

### New Database Tables
- `conversations` - In-app messaging
- `messages` - Individual messages
- `volunteer_availability` - Weekly schedule slots
- `background_checks` - Volunteer verification documents
- `email_verifications` - Email verification tokens

### New API Endpoints
- `POST /api/messages` - Send a message
- `GET /api/messages/conversations` - List conversations
- `GET /api/messages/conversation/{id}` - Get conversation messages
- `GET/POST /api/volunteer/availability` - Manage availability
- `GET/POST /api/volunteer/background-check` - Manage background check
- `GET /api/admin/background-checks` - Admin view all checks
- `PUT /api/admin/background-checks/{id}` - Approve/reject
- `POST /api/auth/resend-verification` - Resend verification email
- `GET /api/auth/verify-email/{token}` - Verify email
- `GET /api/requests/export` - Export history (CSV/JSON)
- `GET /api/translations/{lang}` - Get translations
- `PUT /api/user/language` - Set language preference

### New Frontend Routes
- `/messages` - In-app messaging
- `/messages/:conversationId` - Specific conversation
- `/volunteer-calendar` - Availability calendar
- `/background-check` - Background check application
- `/verify-email/:token` - Email verification

## Prioritized Backlog

### P0 - Critical (DONE)
- [x] SendGrid sender verification - FIXED (using jamaica-care.com domain)
- [x] Account lockout security - DONE
- [x] Dark mode - DONE
- [x] Request categories & urgency - DONE

### P1 - Awaiting Credentials
- [ ] **WiPay Payment Integration** - Backend ready, needs Merchant ID & API Key
- [ ] SMS Notifications (Twilio) - Alert users when volunteers respond

### P2 - Future Enhancements
- [ ] Native mobile app (React Native/Flutter)
- [ ] Corporate Volunteer Programs
- [ ] Physical SOS button (IoT)
- [ ] Backend refactoring (server.py ~4500 lines, needs split into routers)

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123

## SendGrid Configuration (WORKING)
- Sender: `noreply@jamaica-care.com`
- Domain verified: `jamaica-care.com`
- API Key configured in backend/.env

## Key Files Reference
- `/app/backend/server.py` - Main API (~4500 lines, needs refactoring)
- `/app/backend/models.py` - All database models
- `/app/backend/email_service.py` - Email functions
- `/app/frontend/src/app/services/theme.service.ts` - Dark mode
- `/app/frontend/src/app/services/translation.service.ts` - Multi-language
- `/app/frontend/src/app/features/messages/` - In-app messaging
- `/app/frontend/src/app/features/volunteer-calendar/` - Availability calendar
- `/app/frontend/src/app/features/background-check/` - Verification UI
- `/app/frontend/src/app/pages/verify-email/` - Email verification page
