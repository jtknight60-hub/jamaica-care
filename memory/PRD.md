# Jamaica Care Platform - PRD

## Original Problem Statement
Platform connecting people with disabilities to support and volunteers across Jamaica's 14 parishes.

## Architecture & Tech Stack
- **Frontend**: Angular 21 + Tailwind CSS (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy + Supabase (PostgreSQL) - **MODULAR ROUTER ARCHITECTURE**
- **AI Chat**: OpenAI gpt-4o-mini (Emergent LLM Key)
- **Payments**: PayPal + WiPay (Caribbean gateway - MOCKED)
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

### Features Added (March 26, 2026)
- [x] **Stripe → WiPay Migration** - Caribbean payment gateway UI ready
- [x] **Dark Mode Toggle** - Saves preference to localStorage, full CSS support
- [x] **Request Categories** - 8 categories (Medical, Transport, Shopping, etc.)
- [x] **Request Urgency Levels** - 4 levels (Low, Medium, High, Critical)
- [x] **In-App Messaging** - Direct chat between users and volunteers with email notifications
- [x] **Volunteer Availability Calendar** - Weekly schedule management
- [x] **Request History Export** - CSV and JSON export
- [x] **Multi-language Support** - English + Jamaican Patois toggle
- [x] **Volunteer Background Check** - Document upload, references, admin approval
- [x] **Email Verification Flow** - Verification email on signup with 24-hour expiry
- [x] **BACKEND REFACTORING** - Split monolithic server.py into modular routers

### 7-Point UI/UX Checklist (COMPLETED - March 26, 2026)
- [x] **Volunteer Request UI** - Expandable request cards with prominent Accept buttons
- [x] **Messaging UI Buttons** - Message buttons in User/Volunteer dashboards
- [x] **Request Completion Flow** - Mark Complete button triggers review modal
- [x] **Notification Bell Enhancement** - Full request details with inline Accept button
- [x] **Automated Accept Message** - Auto-sends message when volunteer accepts
- [x] **Community Page** - YouTube disability awareness videos + community stories/blog

### New Database Tables
- `conversations` - In-app messaging
- `messages` - Individual messages
- `volunteer_availability` - Weekly schedule slots
- `background_checks` - Volunteer verification documents
- `email_verifications` - Email verification tokens
- `community_stories` - User-submitted community stories/blog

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
- `GET /api/community/stories` - Get community stories
- `POST /api/community/stories` - Submit community story

### New Frontend Routes
- `/messages` - In-app messaging
- `/messages/:conversationId` - Specific conversation
- `/volunteer-calendar` - Availability calendar
- `/background-check` - Background check application
- `/verify-email/:token` - Email verification
- `/community` - Community hub with videos and stories

## Prioritized Backlog

### P0 - Critical (ALL DONE)
- [x] SendGrid sender verification
- [x] Account lockout security
- [x] Dark mode
- [x] Request categories & urgency
- [x] 7-point UI/UX checklist

### P1 - Awaiting Credentials
- [ ] **WiPay Payment Integration** - UI ready, needs Merchant ID & API Key
- [ ] SMS Notifications (Twilio) - Alert users when volunteers respond

### P2 - Future Enhancements
- [ ] Native mobile app (React Native/Flutter)
- [ ] Corporate Volunteer Programs
- [ ] Physical SOS button (IoT)

## Test Credentials
- **Ultimate Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123

## SendGrid Configuration (WORKING)
- Sender: `noreply@jamaica-care.com`
- Domain verified: `jamaica-care.com`
- API Key configured in backend/.env

## Backend Architecture (REFACTORED)
```
/app/backend/
├── routes/
│   ├── auth.py        # Authentication endpoints
│   ├── users.py       # User management
│   ├── requests.py    # Help requests CRUD
│   ├── offers.py      # Volunteer offers
│   ├── messages.py    # In-app messaging
│   ├── volunteers.py  # Volunteer-specific endpoints
│   ├── reviews.py     # Review system
│   ├── admin.py       # Admin dashboard
│   ├── community.py   # Community stories/blog
│   └── misc.py        # Translations, health check
├── schemas/           # Pydantic schemas
├── utils/             # Helper functions
├── models.py          # SQLAlchemy models
├── server.py          # Main entry (~180 lines)
└── server_backup.py   # Legacy monolith (reference only)
```

## Key Files Reference
- `/app/backend/server.py` - Main API entry point
- `/app/backend/routes/*` - All API endpoints
- `/app/backend/models.py` - All database models
- `/app/backend/email_service.py` - Email functions
- `/app/frontend/src/app/features/volunteer/volunteer-dashboard/` - Volunteer UI
- `/app/frontend/src/app/features/user/user-dashboard/` - User UI
- `/app/frontend/src/app/features/messages/` - In-app messaging
- `/app/frontend/src/app/features/community/` - Community hub
- `/app/frontend/src/app/shared/components/notification-bell/` - Notifications
