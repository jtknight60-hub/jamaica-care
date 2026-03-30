-- =====================================================
-- JAMAICA CARE - CLEAN RLS POLICIES (Drop & Recreate)
-- Run this in Supabase SQL Editor
-- =====================================================

-- STEP 1: DROP ALL EXISTING POLICIES ON ALL 14 TABLES
DO $$
DECLARE
    pol RECORD;
BEGIN
    -- Drop all policies on background_checks
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'background_checks' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.background_checks', pol.policyname);
    END LOOP;
    
    -- Drop all policies on community_stories
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'community_stories' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.community_stories', pol.policyname);
    END LOOP;
    
    -- Drop all policies on companies
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'companies' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.companies', pol.policyname);
    END LOOP;
    
    -- Drop all policies on company_invites
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'company_invites' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.company_invites', pol.policyname);
    END LOOP;
    
    -- Drop all policies on company_members
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'company_members' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.company_members', pol.policyname);
    END LOOP;
    
    -- Drop all policies on conversations
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'conversations' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.conversations', pol.policyname);
    END LOOP;
    
    -- Drop all policies on corporate_plans
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'corporate_plans' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.corporate_plans', pol.policyname);
    END LOOP;
    
    -- Drop all policies on email_verifications
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'email_verifications' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.email_verifications', pol.policyname);
    END LOOP;
    
    -- Drop all policies on messages
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'messages' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.messages', pol.policyname);
    END LOOP;
    
    -- Drop all policies on notifications
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'notifications' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.notifications', pol.policyname);
    END LOOP;
    
    -- Drop all policies on reviews
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'reviews' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.reviews', pol.policyname);
    END LOOP;
    
    -- Drop all policies on team_event_participants
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'team_event_participants' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.team_event_participants', pol.policyname);
    END LOOP;
    
    -- Drop all policies on team_events
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'team_events' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.team_events', pol.policyname);
    END LOOP;
    
    -- Drop all policies on volunteer_availability
    FOR pol IN SELECT policyname FROM pg_policies WHERE tablename = 'volunteer_availability' LOOP
        EXECUTE format('DROP POLICY IF EXISTS %I ON public.volunteer_availability', pol.policyname);
    END LOOP;
    
    RAISE NOTICE 'All existing policies dropped successfully';
END $$;

-- STEP 2: ENSURE RLS IS ENABLED
ALTER TABLE IF EXISTS public.background_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.community_stories ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.companies ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.company_invites ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.company_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.corporate_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.email_verifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.team_event_participants ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.team_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.volunteer_availability ENABLE ROW LEVEL SECURITY;

-- STEP 3: CREATE PROPER POLICIES

-- 1. BACKGROUND_CHECKS - Users manage their own
CREATE POLICY "bg_select" ON public.background_checks FOR SELECT USING (user_id = auth.uid()::text);
CREATE POLICY "bg_insert" ON public.background_checks FOR INSERT WITH CHECK (user_id = auth.uid()::text);
CREATE POLICY "bg_update" ON public.background_checks FOR UPDATE USING (user_id = auth.uid()::text);

-- 2. COMMUNITY_STORIES - Public approved, authors manage own
CREATE POLICY "stories_select" ON public.community_stories FOR SELECT USING (is_approved = true OR author_id = auth.uid()::text);
CREATE POLICY "stories_insert" ON public.community_stories FOR INSERT WITH CHECK (author_id = auth.uid()::text);
CREATE POLICY "stories_update" ON public.community_stories FOR UPDATE USING (author_id = auth.uid()::text);
CREATE POLICY "stories_delete" ON public.community_stories FOR DELETE USING (author_id = auth.uid()::text);

-- 3. COMPANIES - View verified or own company
CREATE POLICY "companies_select" ON public.companies FOR SELECT USING (
    status = 'verified' OR id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text)
);
CREATE POLICY "companies_insert" ON public.companies FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);
CREATE POLICY "companies_update" ON public.companies FOR UPDATE USING (
    id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role = 'admin')
);

-- 4. COMPANY_INVITES - Admins/managers only
CREATE POLICY "invites_select" ON public.company_invites FOR SELECT USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "invites_insert" ON public.company_invites FOR INSERT WITH CHECK (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "invites_delete" ON public.company_invites FOR DELETE USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager'))
);

-- 5. COMPANY_MEMBERS - View own company members
CREATE POLICY "members_select" ON public.company_members FOR SELECT USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text)
);
CREATE POLICY "members_insert" ON public.company_members FOR INSERT WITH CHECK (user_id = auth.uid()::text);
CREATE POLICY "members_update" ON public.company_members FOR UPDATE USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role = 'admin')
);
CREATE POLICY "members_delete" ON public.company_members FOR DELETE USING (
    user_id = auth.uid()::text OR company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role = 'admin')
);

-- 6. CONVERSATIONS - Participants only
CREATE POLICY "convos_select" ON public.conversations FOR SELECT USING (
    participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
);
CREATE POLICY "convos_insert" ON public.conversations FOR INSERT WITH CHECK (
    participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
);
CREATE POLICY "convos_update" ON public.conversations FOR UPDATE USING (
    participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
);

-- 7. CORPORATE_PLANS - Public read
CREATE POLICY "plans_select" ON public.corporate_plans FOR SELECT USING (true);

-- 8. EMAIL_VERIFICATIONS - Users own only
CREATE POLICY "email_ver_select" ON public.email_verifications FOR SELECT USING (user_id = auth.uid()::text);
CREATE POLICY "email_ver_insert" ON public.email_verifications FOR INSERT WITH CHECK (user_id = auth.uid()::text);
CREATE POLICY "email_ver_update" ON public.email_verifications FOR UPDATE USING (user_id = auth.uid()::text);

-- 9. MESSAGES - Conversation participants only
CREATE POLICY "msgs_select" ON public.messages FOR SELECT USING (
    conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text)
);
CREATE POLICY "msgs_insert" ON public.messages FOR INSERT WITH CHECK (
    sender_id = auth.uid()::text AND conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text)
);
CREATE POLICY "msgs_update" ON public.messages FOR UPDATE USING (
    conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text)
);

-- 10. NOTIFICATIONS - Users own only
CREATE POLICY "notif_select" ON public.notifications FOR SELECT USING (user_id = auth.uid()::text);
CREATE POLICY "notif_update" ON public.notifications FOR UPDATE USING (user_id = auth.uid()::text);
CREATE POLICY "notif_delete" ON public.notifications FOR DELETE USING (user_id = auth.uid()::text);

-- 11. REVIEWS - Public read, authors manage
CREATE POLICY "reviews_select" ON public.reviews FOR SELECT USING (true);
CREATE POLICY "reviews_insert" ON public.reviews FOR INSERT WITH CHECK (reviewer_id = auth.uid()::text);
CREATE POLICY "reviews_update" ON public.reviews FOR UPDATE USING (reviewer_id = auth.uid()::text);
CREATE POLICY "reviews_delete" ON public.reviews FOR DELETE USING (reviewer_id = auth.uid()::text);

-- 12. TEAM_EVENT_PARTICIPANTS - Company members
CREATE POLICY "participants_select" ON public.team_event_participants FOR SELECT USING (
    event_id IN (SELECT id FROM public.team_events WHERE company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text))
);
CREATE POLICY "participants_insert" ON public.team_event_participants FOR INSERT WITH CHECK (user_id = auth.uid()::text);
CREATE POLICY "participants_delete" ON public.team_event_participants FOR DELETE USING (user_id = auth.uid()::text);

-- 13. TEAM_EVENTS - Company members
CREATE POLICY "events_select" ON public.team_events FOR SELECT USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text)
);
CREATE POLICY "events_insert" ON public.team_events FOR INSERT WITH CHECK (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "events_update" ON public.team_events FOR UPDATE USING (
    created_by = auth.uid()::text OR company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "events_delete" ON public.team_events FOR DELETE USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text AND role = 'admin')
);

-- 14. VOLUNTEER_AVAILABILITY - Public read, users manage own
CREATE POLICY "avail_select" ON public.volunteer_availability FOR SELECT USING (true);
CREATE POLICY "avail_insert" ON public.volunteer_availability FOR INSERT WITH CHECK (user_id = auth.uid()::text);
CREATE POLICY "avail_update" ON public.volunteer_availability FOR UPDATE USING (user_id = auth.uid()::text);
CREATE POLICY "avail_delete" ON public.volunteer_availability FOR DELETE USING (user_id = auth.uid()::text);

-- DONE
DO $$ BEGIN RAISE NOTICE 'All RLS policies created successfully!'; END $$;
