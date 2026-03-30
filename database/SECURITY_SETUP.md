# Jamaica Care - Security Setup Instructions

## 🔒 Row Level Security (RLS) Setup

### What is RLS?
Row Level Security ensures that users can only access the data they're authorized to see. Without RLS, any authenticated user could potentially access ALL data in your tables.

### ⚠️ Current Issue
Your Supabase Security Advisor shows **15 errors** - 14 tables with RLS disabled and 1 sensitive column exposure warning.

### 📋 Tables Requiring RLS:
1. `public.companies`
2. `public.corporate_plans`
3. `public.company_members`
4. `public.team_events`
5. `public.company_invites`
6. `public.team_event_participants`
7. `public.notifications`
8. `public.reviews`
9. `public.conversations`
10. `public.volunteer_availability`
11. `public.background_checks`
12. `public.email_verifications`
13. `public.messages`
14. `public.community_stories`

---

## 🚀 How to Fix

### Step 1: Open Supabase SQL Editor
1. Go to your Supabase Dashboard
2. Click on **SQL Editor** in the left sidebar
3. Click **New Query**

### Step 2: Run the Migration Script
Copy and paste the contents of:
```
/app/database/migrations/enable_rls_all_tables.sql
```

Or use the simplified version below:

### Step 3: Run this SQL
```sql
-- Enable RLS on all affected tables
ALTER TABLE public.companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.corporate_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.company_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.team_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.company_invites ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.team_event_participants ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.volunteer_availability ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.background_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.email_verifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.community_stories ENABLE ROW LEVEL SECURITY;
```

### Step 4: Verify
1. Go back to **Advisors** → **Security Advisor**
2. Click **Rerun linter**
3. The RLS errors should be resolved

---

## 📝 Important Notes

### Backend API Access
Since your backend uses SQLAlchemy with direct PostgreSQL credentials (not Supabase client), it bypasses RLS entirely. This is the **recommended approach** for server-side operations because:

1. Your FastAPI backend authenticates users via JWT
2. The backend applies its own authorization logic
3. Direct database connections use the postgres superuser which bypasses RLS

### Frontend/Client-Side Access
If you ever add direct Supabase client access from the frontend (using `supabase-js`), then RLS policies become critical for security.

### Service Role Key
For backend operations that need to bypass RLS (like admin tasks), use the Supabase **service_role** key, NOT the **anon** key.

---

## 🔐 About the Browser Deprecation Warnings

The warnings about `SharedStorage`, `Fledge`, and `StorageType.persistent` in your first screenshot are:

1. **Not security issues** - they're informational warnings
2. **Not from your code** - they come from browser Privacy Sandbox features
3. **Won't break your app** - these APIs aren't used by Jamaica Care

These appear in Chrome DevTools when the browser detects sites that might be affected by future API changes. You can safely ignore them.

---

## ✅ Checklist

- [ ] Run the RLS migration script in Supabase SQL Editor
- [ ] Rerun the Security Advisor linter
- [ ] Verify 0 errors remaining
- [ ] Test that the app still works normally (login, create requests, etc.)
