# Jamaica Care Platform - PRD

## Project Overview
Jamaica Care is a platform connecting people with disabilities to support and opportunities through community-driven volunteering across Jamaica's 14 parishes.

## Architecture
- **Frontend**: Angular 21 + Tailwind CSS + Bootstrap (PWA)
- **Backend**: Python/FastAPI + SQLAlchemy
- **Database**: Supabase (PostgreSQL)
- **AI Chat**: Emergent LLM Key (OpenAI gpt-4o-mini)
- **Payments**: PayPal only (Stripe removed)
- **Auth**: JWT + Google OAuth (Emergent Auth)

## What's Been Implemented (March 2024)

### Profile Pictures & Avatar System (NEW)
- ✅ **Profile Page** (`/profile`)
  - Avatar display with initials fallback
  - Profile photo upload (JPEG, PNG, WebP, GIF - max 5MB)
  - Edit profile with name, phone, parish
  - Volunteer stats display (points, level, badges)
  - Account settings links

- ✅ **Avatar Upload API**
  - POST `/api/users/avatar` - Upload profile picture
  - DELETE `/api/users/avatar` - Remove picture
  - Static file serving for uploaded images

### Volunteer Verification Badges (NEW)
- ✅ Verified badge on profile cards
- ✅ Verification status in profile page
- ✅ Training completion awards verified status

### Parish-Based Volunteer Matching (NEW)
- ✅ **Matching Algorithm** (`/api/volunteers/match`)
  - Prioritizes same-parish volunteers
  - Falls back to same-region volunteers
  - Sorts by verification status and points
  - Returns match scores for each volunteer

- ✅ **Nearby Volunteers** (`/api/volunteers/nearby`)
  - Location-based matching with radius filter
  - Distance calculation using coordinates

### Legal Protection (Complete)
- ✅ Terms of Service (`/terms`)
- ✅ Privacy Policy (`/privacy`)
- ✅ Disclaimers (`/disclaimer`)
  - Emergency: Call 119/110, not Jamaica Care
  - Volunteer independence disclaimer
  - Liability limitations

### Real-Time Notifications (Complete)
- ✅ WebSocket support (`/api/ws/notifications/{user_id}`)
- ✅ Push notifications with browser permission
- ✅ Notification bell in header with unread count
- ✅ Admin broadcast capabilities

### Previously Implemented
- ✅ Leaderboard & Gamification
- ✅ PWA (Installable mobile app)
- ✅ Live Map with parish markers
- ✅ Volunteer Training/Verification
- ✅ Admin Dashboard & User Management
- ✅ AI Chatbot
- ✅ PayPal Payments

## API Endpoints Summary

### Profile & Avatar (NEW)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/users/profile | Get user profile with is_verified, parish |
| PUT | /api/users/profile | Update profile (name, phone, parish) |
| POST | /api/users/avatar | Upload profile picture |
| DELETE | /api/users/avatar | Remove profile picture |

### Volunteer Matching (NEW)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/volunteers/match | Get matched volunteers by parish |
| GET | /api/volunteers/nearby | Get volunteers by location radius |

## Test Results
- **Backend**: 20/20 tests passed (100%)
- **Frontend**: All features working (100%)
- Test credentials: admin@jamaicacare.com / admin123

## Prioritized Backlog

### P0 (Critical) - ALL DONE ✅
- ✅ Profile pictures & avatars
- ✅ Volunteer verification badges
- ✅ Parish-based matching
- ✅ Legal pages & disclaimers
- ✅ Real-time notifications

### P1 (High) - Next Up
- [ ] **Jamaican Payment Gateway** (WiPay Caribbean)
- [ ] Profile photo cropping/resize

### P2 (Medium) - Future
- [ ] Native mobile app (React Native/Flutter)
- [ ] Physical SOS button (IoT)
- [ ] Email notifications (SendGrid)

## Key Files
- `/app/frontend/src/app/pages/profile/` - Profile page
- `/app/frontend/src/app/shared/components/notification-bell/` - Notification bell
- `/app/frontend/src/app/pages/legal/` - Terms, Privacy, Disclaimer
- `/app/backend/server.py` - All API endpoints
- `/app/backend/uploads/avatars/` - Uploaded avatar images

## Emergency Contacts (Jamaica)
- Police/Fire/Ambulance: 119
- Police Emergency: 110
