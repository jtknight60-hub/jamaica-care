-- =============================================
-- SUPABASE ROW LEVEL SECURITY (RLS) SETUP
-- Jamaica Care Platform
-- Run this in Supabase SQL Editor
-- =============================================

-- ============================================
-- 1. PARISH_SPONSORS TABLE
-- ============================================

-- Enable RLS
ALTER TABLE public.parish_sponsors ENABLE ROW LEVEL SECURITY;

-- Policy: Allow anyone to read approved sponsors (public display)
CREATE POLICY "Anyone can view approved sponsors"
ON public.parish_sponsors
FOR SELECT
USING (status = 'approved');

-- Policy: Allow authenticated users to insert (submit applications)
CREATE POLICY "Authenticated users can submit sponsor applications"
ON public.parish_sponsors
FOR INSERT
TO authenticated
WITH CHECK (true);

-- Policy: Allow service role full access (for backend/admin operations)
CREATE POLICY "Service role has full access to sponsors"
ON public.parish_sponsors
FOR ALL
TO service_role
USING (true)
WITH CHECK (true);


-- ============================================
-- 2. BUSINESS_BADGES TABLE
-- ============================================

-- Enable RLS
ALTER TABLE public.business_badges ENABLE ROW LEVEL SECURITY;

-- Policy: Allow anyone to read approved badges (public display)
CREATE POLICY "Anyone can view approved badges"
ON public.business_badges
FOR SELECT
USING (status = 'approved');

-- Policy: Allow authenticated users to insert (submit applications)
CREATE POLICY "Authenticated users can submit badge applications"
ON public.business_badges
FOR INSERT
TO authenticated
WITH CHECK (true);

-- Policy: Allow service role full access (for backend/admin operations)
CREATE POLICY "Service role has full access to badges"
ON public.business_badges
FOR ALL
TO service_role
USING (true)
WITH CHECK (true);


-- ============================================
-- 3. PUSH_SUBSCRIPTIONS TABLE
-- ============================================

-- Enable RLS
ALTER TABLE public.push_subscriptions ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see their own subscriptions
CREATE POLICY "Users can view own push subscriptions"
ON public.push_subscriptions
FOR SELECT
TO authenticated
USING (user_id = auth.uid()::text);

-- Policy: Users can insert their own subscriptions
CREATE POLICY "Users can create own push subscriptions"
ON public.push_subscriptions
FOR INSERT
TO authenticated
WITH CHECK (user_id = auth.uid()::text);

-- Policy: Users can update their own subscriptions
CREATE POLICY "Users can update own push subscriptions"
ON public.push_subscriptions
FOR UPDATE
TO authenticated
USING (user_id = auth.uid()::text)
WITH CHECK (user_id = auth.uid()::text);

-- Policy: Users can delete their own subscriptions
CREATE POLICY "Users can delete own push subscriptions"
ON public.push_subscriptions
FOR DELETE
TO authenticated
USING (user_id = auth.uid()::text);

-- Policy: Allow service role full access (for backend operations)
CREATE POLICY "Service role has full access to push subscriptions"
ON public.push_subscriptions
FOR ALL
TO service_role
USING (true)
WITH CHECK (true);


-- ============================================
-- VERIFICATION
-- ============================================
-- After running, check RLS is enabled:

SELECT 
    schemaname,
    tablename,
    rowsecurity
FROM pg_tables 
WHERE tablename IN ('parish_sponsors', 'business_badges', 'push_subscriptions');

-- Should show rowsecurity = true for all three tables
