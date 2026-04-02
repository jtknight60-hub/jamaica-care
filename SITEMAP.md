# Jamaica Care - Complete Sitemap

**Last Updated:** April 2, 2026  
**URL:** https://jamaica-care.com

---

## 🏠 PUBLIC PAGES (No Login Required)

| Route | Page | Description |
|-------|------|-------------|
| `/` | Home | Landing page with hero, features, testimonials |
| `/home` | Home | Same as above |
| `/about` | About Us | Mission, team, impact statistics |
| `/contact` | Contact | Contact form, locations, support info |
| `/volunteer` | Become a Volunteer | Volunteer registration & info |
| `/community` | Community | Community stories, updates |
| `/leaderboard` | Leaderboard | Top volunteers rankings |
| `/live-map` | Live Map | Real-time map of volunteers & requests |
| `/donate` | Donate | PayPal/WiPay donations + AI Donation Assistant |
| `/pricing` | Pricing | Premium plans & features |
| `/privacy` | Privacy Policy | Privacy & data handling |
| `/terms` | Terms of Service | Legal terms |
| `/disclaimer` | Disclaimer | Legal disclaimer |
| `/sos` | SOS Emergency | Emergency help system |

---

## 🔐 AUTHENTICATION

| Route | Page | Description |
|-------|------|-------------|
| `/login` | Login | Email/password + Google/Facebook OAuth |
| `/register` | Register | Create new account |
| `/forgot-password` | Forgot Password | Password reset request |
| `/change-password` | Change Password | Update password (logged in) |
| `/verify-email/:token` | Verify Email | Email verification link |
| `/google-callback` | Google OAuth | OAuth callback handler |
| `/facebook-callback` | Facebook OAuth | OAuth callback handler |
| `/social-callback` | Social OAuth | Generic OAuth callback |

---

## 👤 USER PAGES (Login Required - Any Role)

| Route | Page | Access | Description |
|-------|------|--------|-------------|
| `/profile` | Profile | All Users | View/edit profile, skills, reviews |
| `/requests` | My Requests | User/Volunteer/Admin | View help requests |
| `/request-details/:id` | Request Details | User/Volunteer/Admin | Single request view |
| `/offers` | My Offers | User/Volunteer/Admin | Offers received/sent |
| `/notifications` | Notifications | All Users | Push notification preferences |
| `/messages` | Messages | All Users | Chat inbox |
| `/messages/:conversationId` | Conversation | All Users | Individual chat thread |
| `/my-impact` | Impact Dashboard | All Users | Personal impact stats & milestones |

---

## 📊 DASHBOARDS

| Route | Page | Access | Description |
|-------|------|--------|-------------|
| `/dashboard` | Dashboard | All Users | Smart redirect to role dashboard |
| `/user-dashboard` | User Dashboard | User/Admin | Requestor's dashboard |
| `/volunteer-dashboard` | Volunteer Dashboard | Volunteer/Admin | Volunteer's main hub |
| `/admin-dashboard` | Admin Dashboard | Admin Only | Platform management |

---

## 🤝 VOLUNTEER PAGES (Volunteer/Admin Only)

| Route | Page | Description |
|-------|------|-------------|
| `/volunteer-offers` | Volunteer Offers | Offers to help on requests |
| `/volunteer-training` | Training Course | 3-module training + quiz |
| `/volunteer-calendar` | Availability Calendar | Set weekly availability |
| `/background-check` | Background Check | Submit verification docs |
| `/map` | Find Requests | Map view of nearby requests |
| `/location` | Location Settings | GPS tracking preferences |

---

## 👔 CORPORATE PAGES

| Route | Page | Access | Description |
|-------|------|--------|-------------|
| `/corporate` | Corporate Home | Public | Corporate volunteering info |
| `/corporate/register` | Register Company | Public | Create corporate account |
| `/corporate/join` | Join Team | Auth | Join existing team |
| `/corporate/join/:code` | Join via Code | Auth | Join with invite code |
| `/corporate/leaderboard` | Corporate Leaderboard | Auth | Company rankings |
| `/corporate/pricing` | Corporate Pricing | Public | Enterprise plans |

---

## ⭐ PREMIUM FEATURES

| Route | Page | Access | Description |
|-------|------|--------|-------------|
| `/premium/recurring-donations` | Recurring Donations | Auth | Set up monthly giving |
| `/premium/sponsor-parish` | Sponsor a Parish | Auth | Adopt a parish program |
| `/premium/business-badge` | Business Badge | Auth | Verified business badge |
| `/premium/volunteer-tools` | Volunteer Pro Tools | Auth | Advanced volunteer features |

---

## 🛡️ ADMIN PAGES (Admin Only)

| Route | Page | Description |
|-------|------|-------------|
| `/admin` | Admin Home | Admin control center |
| `/admin/analytics` | Analytics | Platform metrics & reports |
| `/admin/advanced-analytics` | Advanced Analytics | Detailed data analysis |
| `/admin/manage-sponsors` | Manage Sponsors | Sponsor relationships |
| `/admin/manage-badges` | Manage Badges | Badge system management |

---

## 💳 PAYMENT PAGES

| Route | Page | Description |
|-------|------|-------------|
| `/payment/success` | Payment Success | Post-payment confirmation |
| `/payment/cancel` | Payment Cancelled | Payment cancellation |
| `/donation/success` | Donation Success | Donation confirmation |

---

## 🤖 AI FEATURES (API Endpoints)

| Endpoint | Feature | Access |
|----------|---------|--------|
| `/api/ai/coach` | Volunteer Coach | Volunteers |
| `/api/ai/donation-assist` | Donation Assistant | Public |
| `/api/ai/donation-suggest` | AI Amount Suggestion | Public |
| `/api/ai/sos-chat` | SOS Response Agent | Auth |
| `/api/ai/match-volunteers` | Smart Matching | Admin |
| `/api/ai/triage-request` | Request Triage | Admin |
| `/api/ai/moderate` | Content Moderation | Admin |
| `/api/ai/translate` | Translation | Auth |

---

## 🔔 REAL-TIME FEATURES

| Endpoint | Feature | Description |
|----------|---------|-------------|
| `wss://.../api/ws/notifications/{user_id}` | WebSocket | Real-time notifications |
| Push Notifications | Service Worker | Background push alerts |

---

## 📱 UI WIDGETS

| Widget | Location | Description |
|--------|----------|-------------|
| SOS Button | Bottom-right (red) | Emergency help trigger |
| AI Coach | Bottom-right (green) | Volunteer coaching (volunteers only) |
| Chatbot | Bottom-right (blue) | General help chatbot |
| Theme Toggle | Header | Light/dark mode switch |
| Language Selector | Header | EN/ES/FR/Patois |

---

## 🗺️ VISUAL SITEMAP

```
Jamaica Care
│
├── 🏠 PUBLIC
│   ├── / (Home)
│   ├── /about
│   ├── /contact
│   ├── /volunteer
│   ├── /community
│   ├── /leaderboard
│   ├── /live-map
│   ├── /donate ← AI Donation Assistant
│   ├── /pricing
│   ├── /sos
│   └── /privacy, /terms, /disclaimer
│
├── 🔐 AUTH
│   ├── /login
│   ├── /register
│   ├── /forgot-password
│   └── /verify-email/:token
│
├── 👤 USER (Any Logged In)
│   ├── /profile
│   ├── /requests
│   ├── /offers
│   ├── /messages
│   ├── /notifications
│   └── /my-impact ← Impact Dashboard
│
├── 🤝 VOLUNTEER
│   ├── /volunteer-dashboard ← AI Coach Widget
│   ├── /volunteer-training → Certificate
│   ├── /volunteer-calendar
│   ├── /background-check
│   └── /volunteer-offers
│
├── 👔 CORPORATE
│   ├── /corporate
│   ├── /corporate/register
│   ├── /corporate/join/:code
│   ├── /corporate/leaderboard
│   └── /corporate/pricing
│
├── ⭐ PREMIUM
│   ├── /premium/recurring-donations
│   ├── /premium/sponsor-parish
│   ├── /premium/business-badge
│   └── /premium/volunteer-tools
│
└── 🛡️ ADMIN
    ├── /admin-dashboard
    ├── /admin/analytics
    ├── /admin/advanced-analytics
    ├── /admin/manage-sponsors
    └── /admin/manage-badges
```

---

## 📊 PAGE COUNT SUMMARY

| Category | Count |
|----------|-------|
| Public Pages | 14 |
| Auth Pages | 7 |
| User Pages | 8 |
| Volunteer Pages | 6 |
| Corporate Pages | 6 |
| Premium Pages | 4 |
| Admin Pages | 5 |
| Payment Pages | 3 |
| **TOTAL** | **53 routes** |

---

*Generated for Jamaica Care Platform - April 2026*
