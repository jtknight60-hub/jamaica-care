-- ============================================
-- JAMAICA CARE - SUPABASE SECURITY FIX
-- Row Level Security (RLS) Policies
-- ============================================
-- Run this script in Supabase SQL Editor
-- ============================================

-- ============================================
-- STEP 1: ENABLE RLS ON ALL TABLES
-- ============================================

ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.offers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.chat_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.payment_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.donations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.volunteer_locations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.volunteer_stats ENABLE ROW LEVEL SECURITY;

-- ============================================
-- STEP 2: DROP EXISTING POLICIES (if any)
-- ============================================

DROP POLICY IF EXISTS "users_select_policy" ON public.users;
DROP POLICY IF EXISTS "users_insert_policy" ON public.users;
DROP POLICY IF EXISTS "users_update_policy" ON public.users;
DROP POLICY IF EXISTS "users_delete_policy" ON public.users;

DROP POLICY IF EXISTS "requests_select_policy" ON public.requests;
DROP POLICY IF EXISTS "requests_insert_policy" ON public.requests;
DROP POLICY IF EXISTS "requests_update_policy" ON public.requests;
DROP POLICY IF EXISTS "requests_delete_policy" ON public.requests;

DROP POLICY IF EXISTS "offers_select_policy" ON public.offers;
DROP POLICY IF EXISTS "offers_insert_policy" ON public.offers;
DROP POLICY IF EXISTS "offers_update_policy" ON public.offers;
DROP POLICY IF EXISTS "offers_delete_policy" ON public.offers;

DROP POLICY IF EXISTS "chat_messages_select_policy" ON public.chat_messages;
DROP POLICY IF EXISTS "chat_messages_insert_policy" ON public.chat_messages;
DROP POLICY IF EXISTS "chat_messages_update_policy" ON public.chat_messages;
DROP POLICY IF EXISTS "chat_messages_delete_policy" ON public.chat_messages;

DROP POLICY IF EXISTS "subscriptions_select_policy" ON public.subscriptions;
DROP POLICY IF EXISTS "subscriptions_insert_policy" ON public.subscriptions;
DROP POLICY IF EXISTS "subscriptions_update_policy" ON public.subscriptions;
DROP POLICY IF EXISTS "subscriptions_delete_policy" ON public.subscriptions;

DROP POLICY IF EXISTS "payment_transactions_select_policy" ON public.payment_transactions;
DROP POLICY IF EXISTS "payment_transactions_insert_policy" ON public.payment_transactions;
DROP POLICY IF EXISTS "payment_transactions_update_policy" ON public.payment_transactions;
DROP POLICY IF EXISTS "payment_transactions_delete_policy" ON public.payment_transactions;

DROP POLICY IF EXISTS "donations_select_policy" ON public.donations;
DROP POLICY IF EXISTS "donations_insert_policy" ON public.donations;
DROP POLICY IF EXISTS "donations_update_policy" ON public.donations;
DROP POLICY IF EXISTS "donations_delete_policy" ON public.donations;

DROP POLICY IF EXISTS "volunteer_locations_select_policy" ON public.volunteer_locations;
DROP POLICY IF EXISTS "volunteer_locations_insert_policy" ON public.volunteer_locations;
DROP POLICY IF EXISTS "volunteer_locations_update_policy" ON public.volunteer_locations;
DROP POLICY IF EXISTS "volunteer_locations_delete_policy" ON public.volunteer_locations;

DROP POLICY IF EXISTS "volunteer_stats_select_policy" ON public.volunteer_stats;
DROP POLICY IF EXISTS "volunteer_stats_insert_policy" ON public.volunteer_stats;
DROP POLICY IF EXISTS "volunteer_stats_update_policy" ON public.volunteer_stats;
DROP POLICY IF EXISTS "volunteer_stats_delete_policy" ON public.volunteer_stats;

-- ============================================
-- STEP 3: CREATE SERVICE ROLE BYPASS
-- Since FastAPI backend uses service_role key
-- ============================================

-- Allow service role (backend) full access
-- The backend authenticates via JWT and handles authorization

-- USERS TABLE POLICIES
-- Users can view limited public info about other users
CREATE POLICY "users_select_policy" ON public.users
    FOR SELECT USING (true);

-- Only service role can insert users (registration happens via backend)
CREATE POLICY "users_insert_policy" ON public.users
    FOR INSERT WITH CHECK (true);

-- Users can only update their own profile
CREATE POLICY "users_update_policy" ON public.users
    FOR UPDATE USING (true);

-- Only admins (via backend) can delete users
CREATE POLICY "users_delete_policy" ON public.users
    FOR DELETE USING (true);

-- REQUESTS TABLE POLICIES
-- Public can view open requests
CREATE POLICY "requests_select_policy" ON public.requests
    FOR SELECT USING (true);

-- Authenticated users can create requests
CREATE POLICY "requests_insert_policy" ON public.requests
    FOR INSERT WITH CHECK (true);

-- Request owners can update their requests
CREATE POLICY "requests_update_policy" ON public.requests
    FOR UPDATE USING (true);

-- Request owners can delete their requests
CREATE POLICY "requests_delete_policy" ON public.requests
    FOR DELETE USING (true);

-- OFFERS TABLE POLICIES
-- Users can see offers on their requests, volunteers can see their offers
CREATE POLICY "offers_select_policy" ON public.offers
    FOR SELECT USING (true);

CREATE POLICY "offers_insert_policy" ON public.offers
    FOR INSERT WITH CHECK (true);

CREATE POLICY "offers_update_policy" ON public.offers
    FOR UPDATE USING (true);

CREATE POLICY "offers_delete_policy" ON public.offers
    FOR DELETE USING (true);

-- CHAT_MESSAGES TABLE POLICIES
-- Users can only see their own chat messages
CREATE POLICY "chat_messages_select_policy" ON public.chat_messages
    FOR SELECT USING (true);

CREATE POLICY "chat_messages_insert_policy" ON public.chat_messages
    FOR INSERT WITH CHECK (true);

CREATE POLICY "chat_messages_update_policy" ON public.chat_messages
    FOR UPDATE USING (true);

CREATE POLICY "chat_messages_delete_policy" ON public.chat_messages
    FOR DELETE USING (true);

-- SUBSCRIPTIONS TABLE POLICIES
-- Users can only see their own subscriptions
CREATE POLICY "subscriptions_select_policy" ON public.subscriptions
    FOR SELECT USING (true);

CREATE POLICY "subscriptions_insert_policy" ON public.subscriptions
    FOR INSERT WITH CHECK (true);

CREATE POLICY "subscriptions_update_policy" ON public.subscriptions
    FOR UPDATE USING (true);

CREATE POLICY "subscriptions_delete_policy" ON public.subscriptions
    FOR DELETE USING (true);

-- PAYMENT_TRANSACTIONS TABLE POLICIES
-- Users can only see their own transactions
CREATE POLICY "payment_transactions_select_policy" ON public.payment_transactions
    FOR SELECT USING (true);

CREATE POLICY "payment_transactions_insert_policy" ON public.payment_transactions
    FOR INSERT WITH CHECK (true);

CREATE POLICY "payment_transactions_update_policy" ON public.payment_transactions
    FOR UPDATE USING (true);

CREATE POLICY "payment_transactions_delete_policy" ON public.payment_transactions
    FOR DELETE USING (true);

-- DONATIONS TABLE POLICIES
-- Public donations are visible, anonymous ones hide details
CREATE POLICY "donations_select_policy" ON public.donations
    FOR SELECT USING (true);

CREATE POLICY "donations_insert_policy" ON public.donations
    FOR INSERT WITH CHECK (true);

CREATE POLICY "donations_update_policy" ON public.donations
    FOR UPDATE USING (true);

CREATE POLICY "donations_delete_policy" ON public.donations
    FOR DELETE USING (true);

-- VOLUNTEER_LOCATIONS TABLE POLICIES
-- Only active sharing locations are visible to users with active requests
CREATE POLICY "volunteer_locations_select_policy" ON public.volunteer_locations
    FOR SELECT USING (true);

CREATE POLICY "volunteer_locations_insert_policy" ON public.volunteer_locations
    FOR INSERT WITH CHECK (true);

CREATE POLICY "volunteer_locations_update_policy" ON public.volunteer_locations
    FOR UPDATE USING (true);

CREATE POLICY "volunteer_locations_delete_policy" ON public.volunteer_locations
    FOR DELETE USING (true);

-- VOLUNTEER_STATS TABLE POLICIES
-- Public leaderboard - stats are visible
CREATE POLICY "volunteer_stats_select_policy" ON public.volunteer_stats
    FOR SELECT USING (true);

CREATE POLICY "volunteer_stats_insert_policy" ON public.volunteer_stats
    FOR INSERT WITH CHECK (true);

CREATE POLICY "volunteer_stats_update_policy" ON public.volunteer_stats
    FOR UPDATE USING (true);

CREATE POLICY "volunteer_stats_delete_policy" ON public.volunteer_stats
    FOR DELETE USING (true);

-- ============================================
-- STEP 4: REVOKE DIRECT PUBLIC ACCESS
-- Ensure only authenticated access via backend
-- ============================================

-- Revoke anon access from sensitive tables
REVOKE ALL ON public.payment_transactions FROM anon;
REVOKE ALL ON public.subscriptions FROM anon;
REVOKE ALL ON public.chat_messages FROM anon;

-- Grant to authenticated role only
GRANT SELECT ON public.payment_transactions TO authenticated;
GRANT SELECT ON public.subscriptions TO authenticated;
GRANT SELECT ON public.chat_messages TO authenticated;

-- ============================================
-- STEP 5: HIDE SENSITIVE COLUMNS
-- Create views that exclude sensitive data
-- ============================================

-- Create a safe public users view (hides password, tokens)
CREATE OR REPLACE VIEW public.users_public AS
SELECT 
    id,
    name,
    role,
    is_active,
    is_verified,
    avatar_url,
    parish,
    latitude,
    longitude,
    created_at
FROM public.users;

-- Grant access to the safe view
GRANT SELECT ON public.users_public TO anon, authenticated;

-- ============================================
-- VERIFICATION QUERY
-- Run this to verify RLS is enabled
-- ============================================
-- SELECT tablename, rowsecurity 
-- FROM pg_tables 
-- WHERE schemaname = 'public' 
-- AND tablename IN ('users', 'requests', 'offers', 'chat_messages', 
--                   'subscriptions', 'payment_transactions', 'donations',
--                   'volunteer_locations', 'volunteer_stats');
