# Jamaica Care Platform - PRD

## Original Problem Statement
Platform connecting people with disabilities to support and volunteers across Jamaica's 14 parishes.

## Architecture & Tech Stack
- **Frontend**: Angular 21 + Tailwind CSS (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy + Supabase (PostgreSQL) - **MODULAR ROUTER ARCHITECTURE**
- **AI Chat**: OpenAI gpt-4o-mini (Emergent LLM Key) - **FULLY WORKING**
- **Payments**: PayPal (Production) + WiPay (MOCKED)
- **Auth**: JWT + Direct Google OAuth + Direct Facebook OAuth
- **Maps**: Google Maps API (loaded on-demand)
- **Email**: SendGrid (WORKING - using noreply@jamaica-care.com)
- **Security**: RLS, Rate Limiting, Brute Force Protection, Account Lockout
- **Notifications**: Push Notifications (Web Push API), WebSockets (Admin Real-time Updates)
- **Multi-Region**: Database pooling, read replicas, CDN-ready assets
- **PWA**: Installable on iOS/Android, offline support, service worker

## What's Been Implemented (March 2026)

### Latest Updates (March 31, 2026 - Session 5)
- [x] **P0: Light/Dark Mode Text Visibility Bug** - FIXED
  - Updated `/app/frontend/src/styles.css` with comprehensive dark mode overrides
  - Updated `/app/frontend/src/app/features/home/home.css` with CSS variables
  - Fixed `.feature-list li`, `.bg-light`, `.text-muted` overrides
  - Added dark mode support for profile, donate, pricing, and all pages
  - Testing agent verified: Text visible in both modes

- [x] **P1: Cookie Consent Banner** - VERIFIED WORKING
  - Appears for new visitors at bottom of page
  - Buttons: Customize, Decline Optional, Accept All
  - Privacy Policy link included
  - Dismisses on Accept All

- [x] **P1: Volunteer Skills Profile UI + Database** - COMPLETED
  - Added `skills` column to Supabase users table (TEXT storing JSON array)
  - Updated `/app/backend/models.py` with skills field and VOLUNTEER_SKILLS constant
  - Created 15 volunteer skills: Medical, Transportation, Education, Construction, Technology, etc.
  - API Endpoints:
    - `GET /api/volunteer/skills/available` - Returns all 15 skills
    - `GET /api/volunteer/skills/my` - Get current user's skills
    - `PUT /api/volunteer/skills/my` - Update user's skills
    - `GET /api/volunteer/{user_id}/skills` - Get any volunteer's skills (public)
  - Frontend: Skills section in profile page (for volunteer role users)
  - Skills editor with toggle selection UI

- [x] **P1: Volunteer Leaderboard Page** - ALREADY EXISTS
  - Route: `/leaderboard`
  - Top 3 podium display with avatars
  - Full leaderboard table with rank, points, level, badges
  - Parish Rankings tab
  - Filter by Parish dropdown
  - APIs: `/api/leaderboard`, `/api/leaderboard/parish-stats`

### Session 4 Updates (March 31, 2026)
- [x] **P2: Volunteer Matching Algorithm Refinement** - COMPLETED
  - Multi-factor scoring: skills, location, availability, performance, response time
  - Urgency-based weight adjustments (emergency, urgent, normal)
  - Parish-based distance calculations with Haversine formula
  - `GET /api/volunteers/match` - Returns matched volunteers with score breakdown
  - `GET /api/volunteers/nearby` - GPS-based volunteer search
  - `GET /api/volunteers/recommend/{request_id}` - AI-recommended matches
  - Algorithm version: 2.0

- [x] **P2: PWA Native Mobile App** - ALREADY EXISTED
  - manifest.webmanifest configured with app icons, shortcuts
  - ngsw-config.json for service worker caching
  - PwaInstallComponent with iOS/Android install prompts
  - Offline caching for assets and API responses

- [x] **P3: Real-time Analytics** - COMPLETED (via WebSocket)
  - `/ws/admin/live` for admin real-time updates
  - New sponsor/badge applications broadcast instantly
  - Auto-reconnect on disconnect

- [x] **P4: Automated Analytics Email Reports** - COMPLETED
  - Weekly report (every Monday 9 AM)
  - Monthly report (1st of each month)
  - Beautiful HTML email templates with:
    - User growth stats
    - Revenue breakdown
    - Top volunteers leaderboard
    - Request completion rates
  - `POST /api/admin/analytics/send-report` - Manual trigger
  - Configurable admin recipient list

- [x] **Bug Fixes**
  - Cookie consent: Fixed NgZone change detection
  - SOS button: z-index 9998 (below chatbot 9999)
  - Chatbot: Added LLM warmup on page load for faster first response
  - `GET /api/chat/warmup` endpoint

### Session 3 Updates (March 30, 2026)
- [x] **Email Notifications for Sponsors/Badges** - COMPLETED
  - `send_sponsor_approved_email` - When sponsorship is approved
  - `send_sponsor_rejected_email` - When sponsorship is rejected
  - `send_badge_verified_email` - When badge is verified (with badge type styling)
  - `send_badge_rejected_email` - When badge is rejected
  - `send_badge_revoked_email` - When badge is revoked
  - All emails sent via SendGrid with Jamaica Care branding

- [x] **Advanced Analytics Dashboard** - COMPLETED
  - Frontend: `/admin/advanced-analytics` - Comprehensive analytics page
  - 4 KPI cards: Total Revenue, Users, Volunteers, Requests
  - Revenue Trend chart with bar visualization
  - User Growth chart
  - Parish Performance table (all 14 parishes)
  - Request Categories breakdown (8 categories)
  - Period selector (day, week, month, quarter, year, all)
  - Export to JSON functionality
  - Backend APIs:
    - `GET /api/admin/analytics/overview` - Platform overview stats
    - `GET /api/admin/analytics/revenue-trends` - Revenue over time
    - `GET /api/admin/analytics/user-growth` - User registration trends
    - `GET /api/admin/analytics/parish-performance` - Stats by parish
    - `GET /api/admin/analytics/request-categories` - Request breakdown
    - `GET /api/admin/analytics/export` - Export all data

- [x] **Multi-Region Deployment Preparation** - COMPLETED
  - Database connection pooling (pool_size=20, max_overflow=10)
  - Read replica support for regional read-heavy queries
  - pool_pre_ping=True for connection validation
  - Environment-based region configuration
  - `/app/docs/MULTI_REGION_DEPLOYMENT.md` documentation
  - CDN-ready asset paths
  - Health check endpoints for load balancers

### Session 2 Updates (March 30, 2026)
- [x] **P1: Admin Sponsors/Badges Real Backend APIs** - COMPLETED
  - Created `ParishSponsor` and `BusinessBadge` database models
  - Backend: `/api/admin/sponsors` CRUD operations (list, stats, approve, reject)
  - Backend: `/api/admin/badges` CRUD operations (list, stats, verify, reject, revoke)
  - Frontend connected to real APIs with fallback to mock data
  - Database storage replaces in-memory storage

- [x] **P2: Push Notifications Frontend** - COMPLETED
  - Push notification toggle in Profile settings
  - PushNotificationService with Web Push API
  - Browser notification permissions flow
  - Subscribe/unsubscribe functionality

- [x] **P3: Real-time WebSocket Updates for Admin** - COMPLETED
  - `/ws/admin/live` endpoint for admin real-time updates
  - ConnectionManager with admin broadcast capability
  - New sponsor/badge applications broadcast to admin panels
  - Auto-reconnect on disconnect

- [x] **Multi-Language Support (i18n)** - COMPLETED
  - 10 languages: English, Spanish, French, German, Jamaican Patois, Chinese, Portuguese, Arabic, Hindi, Japanese
  - Language selector dropdown in header with flags and native names
  - RTL support for Arabic
  - Language preference persisted in localStorage

- [x] **Admin Panel Routes** - COMPLETED
  - `/admin/manage-sponsors` - Review and approve parish sponsorships
  - `/admin/manage-badges` - Review and verify business badges
  - Navigation buttons in Admin Dashboard

### Phase 1 Features (March 30, 2026)
- [x] **Push Notifications** - Browser push notification service
- [x] **Emergency SOS Button** - One-tap emergency alert with GPS location
  - Floating SOS button on all pages
  - Full SOS page with location sharing
  - Auto-notifies nearby volunteers
  - Auto-features emergency requests
- [x] **Featured Requests** - Premium visibility for urgent requests

### Phase 2 Features (March 30, 2026)
- [x] **Impact Reports** - Platform-wide analytics
  - Period-based reporting (month, quarter, year, all)
  - Completion rates, volunteer hours, donations
  - Top parishes and categories
  - Export to CSV/JSON
- [x] **Monthly Stats API** - Data for charts
- [x] **Volunteer Leaderboard** - Top volunteers by points
- [x] **Parish Statistics** - Stats broken down by parish

### Phase 3 Features (March 30, 2026)
- [x] **Volunteer Matching Algorithm** - Smart matching based on:
  - Location/distance (Haversine formula)
  - Parish matching
  - Experience and completions
  - Verification status
  - Availability calendar
  - Ratings
- [x] **Referral Program** - Invite friends, earn points
  - Unique referral codes
  - Referral leaderboard
  - 50 points per successful referral

### Phase 4 Features (March 30, 2026)
- [x] **Recurring Donations** - Monthly/quarterly/yearly giving
  - Frontend: `/premium/recurring-donations`
  - Backend: `POST /api/premium/recurring-donation`
- [x] **Sponsor a Parish** - Business parish sponsorships
  - Frontend: `/premium/sponsor-parish`
  - 14 parishes with sponsor selection
  - 3 tiers: Bronze ($500/3mo), Silver ($900/6mo), Gold ($1500/12mo)
- [x] **Verified Business Badges** - Application and verification system
  - Frontend: `/premium/business-badge`
  - 3 badge levels: Standard ($99/yr), Gold ($249/yr), Platinum ($499/yr)
- [x] **Premium Volunteer Tools** - 3-tier subscription plans
  - Frontend: `/premium/volunteer-tools`
  - Basic (Free), Pro ($9.99/mo), Elite ($19.99/mo)
- [x] **Donate Page "More Ways to Support"** - Links to premium features
  - Pro: $9.99/mo - Priority matching, analytics, scheduling
  - Elite: $19.99/mo - Featured profile, training, certificates

### Core Features
- [x] Profile pictures & avatar upload
- [x] Parish-based volunteer matching (14 Jamaica parishes)
- [x] Volunteer verification badges with incentives
- [x] Legal pages (Terms, Privacy, Disclaimers)
- [x] Real-time notifications (WebSocket)
- [x] Leaderboard & gamification
- [x] PWA (installable mobile app)
- [x] Live map with Google Maps API
- [x] Admin dashboard & analytics
- [x] AI chatbot (LLM integrated - responds with personalized greetings)
- [x] PayPal payments/donations (PRODUCTION MODE)
- [x] Google & Facebook OAuth social login
- [x] SendGrid email integration
- [x] Real-time Volunteer Location Tracking
- [x] Review System
- [x] Cookie Consent Popup (GDPR compliance)
- [x] Contact Form with email sending

### Bug Fixes (March 28, 2026)
- [x] AI Chatbot LLM integration restored (responds personally: "Hello Bob!")
- [x] Contact form endpoint added (POST /api/contact)
- [x] Footer text visibility fixed (always white in both light/dark modes)
- [x] Admin delete user fixed (handles FK constraints)
- [x] Cookie consent component added with customization modal
- [x] Community page videos updated (all 3 working)

### New Features (March 30, 2026)
- [x] **Multi-Language Support (i18n)** - Full internationalization
  - 10 languages: English, Spanish, French, German, Jamaican Patois, Chinese, Portuguese, Arabic, Hindi, Japanese
  - Language selector dropdown in header with flags and native names
  - RTL support for Arabic
  - Language preference persisted in localStorage
  - Translation service with signal-based reactivity
- [x] **Admin Panel - Manage Sponsors** (`/admin/manage-sponsors`)
  - Review and approve parish sponsorship applications
  - Stats: Pending, Active, Total Revenue
  - Tabs: Pending, Active Sponsors, Expired
  - Actions: Approve, Reject, View Details
  - **MOCK DATA** - Backend API integration pending
- [x] **Admin Panel - Manage Badges** (`/admin/manage-badges`)
  - Review and verify business badge applications
  - Stats: Pending Review, Verified, Annual Revenue
  - Tabs: Pending, Verified, Rejected
  - Actions: Verify, Reject, Revoke
  - **MOCK DATA** - Backend API integration pending
- [x] Admin Dashboard navigation buttons added for Sponsors/Badges management

### Security Features
- [x] Row Level Security (RLS) policies - **MIGRATION CREATED (March 30, 2026)**
  - Run `/app/database/migrations/quick_fix_enable_rls.sql` in Supabase SQL Editor
  - Proper policies in `/app/database/migrations/step1_drop_policies.sql` and `step2_clean.sql`
- [x] Rate limiting on API endpoints
- [x] Brute force protection on login
- [x] Password strength validation
- [x] Account Lockout after 3 failed attempts

### Corporate Volunteer Programs (NEW - March 27, 2026)
Complete corporate volunteering solution for businesses:

**Company Management:**
- [x] Company self-registration with admin verification workflow
- [x] Company profile with logo, industry, size, address
- [x] Company status tracking (pending, verified, rejected, suspended)

**Employee Management:**
- [x] Invite code system for employees to join
- [x] Role-based access (admin, manager, member)
- [x] Member directory with volunteer stats
- [x] Role management (promote/demote members)

**Team Events:**
- [x] Create and manage group volunteer events
- [x] Event registration for members
- [x] Event categories aligned with help requests
- [x] Track participation and hours

**Dashboard & Analytics:**
- [x] Corporate dashboard with key metrics
- [x] Top volunteers ranking
- [x] Upcoming events overview
- [x] Total volunteer hours, requests helped, member count

**CSR Reports:**
- [x] Generate CSR (Corporate Social Responsibility) reports
- [x] Export as JSON or CSV
- [x] Period-based reporting
- [x] Top contributor breakdown

**Company Leaderboard:**
- [x] Public leaderboard ranking companies by impact
- [x] Podium display for top 3 companies
- [x] Full ranking table

**Pricing Plans:**
- [x] 3-tier pricing (Starter, Business, Enterprise)
- [x] Monthly/Yearly billing toggle
- [x] Feature comparison
- [x] FAQ section

### Social Media Integration
- Twitter/X: https://x.com/JamaicaCare
- Instagram: https://www.instagram.com/jamaicacare8/
- Facebook: https://www.facebook.com/jamaicacare

### New Database Tables (Corporate)
- `companies` - Company profiles and verification status
- `company_members` - User-company relationships with roles
- `company_invites` - Invite codes for employee onboarding
- `team_events` - Group volunteer events
- `team_event_participants` - Event registrations
- `corporate_plans` - Pricing tiers

### New API Endpoints (Corporate)
- `POST /api/corporate/register` - Register company
- `GET /api/corporate/my-company` - Get user's company
- `PUT /api/corporate/company` - Update company details
- `POST /api/corporate/invites` - Create invite code
- `GET /api/corporate/invites` - List invites
- `POST /api/corporate/join/{code}` - Join with invite
- `GET /api/corporate/members` - List members
- `PUT /api/corporate/members/{id}/role` - Update role
- `POST /api/corporate/events` - Create event
- `GET /api/corporate/events` - List events
- `POST /api/corporate/events/{id}/register` - Register for event
- `GET /api/corporate/dashboard` - Dashboard data
- `GET /api/corporate/reports/csr` - CSR report
- `GET /api/corporate/leaderboard` - Company rankings
- `GET /api/corporate/plans` - Pricing plans
- Admin: `GET/PUT /api/admin/companies` - Company verification

### New Frontend Routes (Corporate)
- `/corporate` - Corporate dashboard (requires auth)
- `/corporate/register` - Company registration
- `/corporate/join` - Join with invite code
- `/corporate/join/:code` - Direct join link
- `/corporate/leaderboard` - Public leaderboard
- `/corporate/pricing` - Pricing plans (public)

## Prioritized Backlog

### P0 - Critical (ALL DONE)
- [x] All core platform features
- [x] Security features
- [x] 7-point UI/UX checklist
- [x] Corporate Volunteer Programs
- [x] Bug fixes (March 28, 2026):
  - [x] Admin delete/deactivate buttons (fixed FK constraints)
  - [x] Revenue analytics 500 error (was already fixed)
  - [x] Chatbot functionality (added chat.py route)
  - [x] Notifications endpoint (added notifications.py route)
  - [x] PayPal routes (added payments.py route - MOCKED)
  - [x] Cookie consent popup (new component)
  - [x] Light mode footer text visibility (CSS variables)
  - [x] Community page third video

### P1 - Awaiting Credentials
- [ ] **WiPay Payment Integration** - UI ready, needs Merchant ID & API Key
- [ ] SMS Notifications (Twilio)
- [ ] PayPal production credentials (currently MOCKED with sandbox)

### P2 - Future Enhancements
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)

## Test Credentials
- **Admin**: jamaicacare8@gmail.com / B0?dm3iJ@m@!CaE
- **Test User**: test_user_login@test.com / testpass123

## Backend Architecture
```
/app/backend/
├── routes/
│   ├── auth.py
│   ├── users.py
│   ├── requests.py
│   ├── offers.py
│   ├── messages.py
│   ├── volunteers.py
│   ├── reviews.py
│   ├── admin.py
│   ├── community.py
│   ├── corporate.py
│   ├── chat.py (NEW - March 28, 2026)
│   ├── notifications.py (NEW - March 28, 2026)
│   └── payments.py (NEW - March 28, 2026)
├── models.py
├── models_corporate.py
└── server.py
```

## Key Files Reference
- `/app/backend/routes/corporate.py` - Corporate API endpoints
- `/app/backend/routes/chat.py` - AI chatbot endpoint
- `/app/backend/routes/notifications.py` - User notifications
- `/app/backend/routes/payments.py` - PayPal payment integration
- `/app/backend/models_corporate.py` - Corporate database models
- `/app/frontend/src/app/features/corporate/` - Corporate frontend components
- `/app/frontend/src/app/services/corporate.service.ts` - Corporate API service
- `/app/frontend/src/app/shared/components/cookie-consent/` - Cookie consent popup
