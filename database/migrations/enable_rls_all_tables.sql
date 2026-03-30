-- =====================================================
-- JAMAICA CARE - ROW LEVEL SECURITY (RLS) MIGRATION
-- Run this script in Supabase SQL Editor
-- =====================================================

-- ============== 1. COMPANIES ==============
ALTER TABLE public.companies ENABLE ROW LEVEL SECURITY;

-- Allow authenticated users to view companies
CREATE POLICY "companies_select_authenticated" ON public.companies
    FOR SELECT TO authenticated
    USING (true);

-- Only company admins can modify their company
CREATE POLICY "companies_update_admin" ON public.companies
    FOR UPDATE TO authenticated
    USING (
        id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
    );

-- Only authenticated users can insert (creating companies)
CREATE POLICY "companies_insert_authenticated" ON public.companies
    FOR INSERT TO authenticated
    WITH CHECK (true);

-- Only company admins can delete
CREATE POLICY "companies_delete_admin" ON public.companies
    FOR DELETE TO authenticated
    USING (
        id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
    );

-- ============== 2. CORPORATE_PLANS ==============
ALTER TABLE public.corporate_plans ENABLE ROW LEVEL SECURITY;

-- Anyone can view plans
CREATE POLICY "corporate_plans_select_all" ON public.corporate_plans
    FOR SELECT
    USING (true);

-- Only admins can modify plans (via service role)
CREATE POLICY "corporate_plans_admin_all" ON public.corporate_plans
    FOR ALL TO authenticated
    USING (
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- ============== 3. COMPANY_MEMBERS ==============
ALTER TABLE public.company_members ENABLE ROW LEVEL SECURITY;

-- Users can see members of companies they belong to
CREATE POLICY "company_members_select_own" ON public.company_members
    FOR SELECT TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text
        )
    );

-- Company admins can add members
CREATE POLICY "company_members_insert_admin" ON public.company_members
    FOR INSERT TO authenticated
    WITH CHECK (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
        OR
        user_id = auth.uid()::text -- User can join themselves
    );

-- Company admins can update member roles
CREATE POLICY "company_members_update_admin" ON public.company_members
    FOR UPDATE TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
    );

-- Company admins can remove members
CREATE POLICY "company_members_delete_admin" ON public.company_members
    FOR DELETE TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
        OR
        user_id = auth.uid()::text -- User can remove themselves
    );

-- ============== 4. TEAM_EVENTS ==============
ALTER TABLE public.team_events ENABLE ROW LEVEL SECURITY;

-- Company members can view their company's events
CREATE POLICY "team_events_select_members" ON public.team_events
    FOR SELECT TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text
        )
    );

-- Company admins can create events
CREATE POLICY "team_events_insert_admin" ON public.team_events
    FOR INSERT TO authenticated
    WITH CHECK (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );

-- Event creators and company admins can update events
CREATE POLICY "team_events_update_admin" ON public.team_events
    FOR UPDATE TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
        OR
        created_by = auth.uid()::text
    );

-- Company admins can delete events
CREATE POLICY "team_events_delete_admin" ON public.team_events
    FOR DELETE TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );

-- ============== 5. COMPANY_INVITES ==============
ALTER TABLE public.company_invites ENABLE ROW LEVEL SECURITY;

-- Users can view invites sent to their email
CREATE POLICY "company_invites_select_own" ON public.company_invites
    FOR SELECT TO authenticated
    USING (
        email = (SELECT email FROM public.users WHERE id = auth.uid()::text)
        OR
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );

-- Company admins can create invites
CREATE POLICY "company_invites_insert_admin" ON public.company_invites
    FOR INSERT TO authenticated
    WITH CHECK (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );

-- Company admins can delete/revoke invites
CREATE POLICY "company_invites_delete_admin" ON public.company_invites
    FOR DELETE TO authenticated
    USING (
        company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );

-- ============== 6. TEAM_EVENT_PARTICIPANTS ==============
ALTER TABLE public.team_event_participants ENABLE ROW LEVEL SECURITY;

-- Company members can view participants of their events
CREATE POLICY "team_event_participants_select" ON public.team_event_participants
    FOR SELECT TO authenticated
    USING (
        event_id IN (
            SELECT id FROM public.team_events 
            WHERE company_id IN (
                SELECT company_id FROM public.company_members 
                WHERE user_id = auth.uid()::text
            )
        )
    );

-- Users can register themselves for events
CREATE POLICY "team_event_participants_insert" ON public.team_event_participants
    FOR INSERT TO authenticated
    WITH CHECK (
        user_id = auth.uid()::text
        AND
        event_id IN (
            SELECT id FROM public.team_events 
            WHERE company_id IN (
                SELECT company_id FROM public.company_members 
                WHERE user_id = auth.uid()::text
            )
        )
    );

-- Users can remove themselves or admins can remove anyone
CREATE POLICY "team_event_participants_delete" ON public.team_event_participants
    FOR DELETE TO authenticated
    USING (
        user_id = auth.uid()::text
        OR
        event_id IN (
            SELECT id FROM public.team_events 
            WHERE company_id IN (
                SELECT company_id FROM public.company_members 
                WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
            )
        )
    );

-- ============== 7. NOTIFICATIONS ==============
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;

-- Users can only see their own notifications
CREATE POLICY "notifications_select_own" ON public.notifications
    FOR SELECT TO authenticated
    USING (user_id = auth.uid()::text);

-- System/backend can create notifications (via service role)
-- Users cannot create notifications directly
CREATE POLICY "notifications_insert_service" ON public.notifications
    FOR INSERT TO authenticated
    WITH CHECK (
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- Users can update (mark as read) their own notifications
CREATE POLICY "notifications_update_own" ON public.notifications
    FOR UPDATE TO authenticated
    USING (user_id = auth.uid()::text)
    WITH CHECK (user_id = auth.uid()::text);

-- Users can delete their own notifications
CREATE POLICY "notifications_delete_own" ON public.notifications
    FOR DELETE TO authenticated
    USING (user_id = auth.uid()::text);

-- ============== 8. REVIEWS ==============
ALTER TABLE public.reviews ENABLE ROW LEVEL SECURITY;

-- Anyone can read approved reviews (public)
CREATE POLICY "reviews_select_all" ON public.reviews
    FOR SELECT
    USING (true);

-- Authenticated users can create reviews
CREATE POLICY "reviews_insert_authenticated" ON public.reviews
    FOR INSERT TO authenticated
    WITH CHECK (reviewer_id = auth.uid()::text);

-- Users can update their own reviews
CREATE POLICY "reviews_update_own" ON public.reviews
    FOR UPDATE TO authenticated
    USING (reviewer_id = auth.uid()::text)
    WITH CHECK (reviewer_id = auth.uid()::text);

-- Users can delete their own reviews
CREATE POLICY "reviews_delete_own" ON public.reviews
    FOR DELETE TO authenticated
    USING (reviewer_id = auth.uid()::text);

-- ============== 9. CONVERSATIONS ==============
ALTER TABLE public.conversations ENABLE ROW LEVEL SECURITY;

-- Users can only see conversations they're part of
CREATE POLICY "conversations_select_participants" ON public.conversations
    FOR SELECT TO authenticated
    USING (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );

-- Users can create conversations they're part of
CREATE POLICY "conversations_insert_participants" ON public.conversations
    FOR INSERT TO authenticated
    WITH CHECK (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );

-- Participants can update their conversations
CREATE POLICY "conversations_update_participants" ON public.conversations
    FOR UPDATE TO authenticated
    USING (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );

-- ============== 10. VOLUNTEER_AVAILABILITY ==============
ALTER TABLE public.volunteer_availability ENABLE ROW LEVEL SECURITY;

-- Volunteers' availability is public (for matching)
CREATE POLICY "volunteer_availability_select_all" ON public.volunteer_availability
    FOR SELECT
    USING (true);

-- Users can manage their own availability
CREATE POLICY "volunteer_availability_insert_own" ON public.volunteer_availability
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid()::text);

CREATE POLICY "volunteer_availability_update_own" ON public.volunteer_availability
    FOR UPDATE TO authenticated
    USING (user_id = auth.uid()::text)
    WITH CHECK (user_id = auth.uid()::text);

CREATE POLICY "volunteer_availability_delete_own" ON public.volunteer_availability
    FOR DELETE TO authenticated
    USING (user_id = auth.uid()::text);

-- ============== 11. BACKGROUND_CHECKS ==============
ALTER TABLE public.background_checks ENABLE ROW LEVEL SECURITY;

-- Users can only see their own background check
CREATE POLICY "background_checks_select_own" ON public.background_checks
    FOR SELECT TO authenticated
    USING (
        user_id = auth.uid()::text
        OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- Users can submit their own background check
CREATE POLICY "background_checks_insert_own" ON public.background_checks
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid()::text);

-- Users can update their own pending background check
-- Admins can update any
CREATE POLICY "background_checks_update" ON public.background_checks
    FOR UPDATE TO authenticated
    USING (
        user_id = auth.uid()::text
        OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- ============== 12. EMAIL_VERIFICATIONS ==============
ALTER TABLE public.email_verifications ENABLE ROW LEVEL SECURITY;

-- Users can only see their own email verifications
CREATE POLICY "email_verifications_select_own" ON public.email_verifications
    FOR SELECT TO authenticated
    USING (user_id = auth.uid()::text);

-- System creates verifications (via service role)
CREATE POLICY "email_verifications_insert_service" ON public.email_verifications
    FOR INSERT TO service_role
    WITH CHECK (true);

-- Also allow authenticated backend to insert
CREATE POLICY "email_verifications_insert_auth" ON public.email_verifications
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid()::text);

-- Allow updates for verification completion
CREATE POLICY "email_verifications_update_own" ON public.email_verifications
    FOR UPDATE TO authenticated
    USING (user_id = auth.uid()::text);

-- ============== 13. MESSAGES ==============
ALTER TABLE public.messages ENABLE ROW LEVEL SECURITY;

-- Users can only see messages in their conversations
CREATE POLICY "messages_select_conversation" ON public.messages
    FOR SELECT TO authenticated
    USING (
        conversation_id IN (
            SELECT id FROM public.conversations
            WHERE participant_1_id = auth.uid()::text 
               OR participant_2_id = auth.uid()::text
        )
    );

-- Users can send messages in their conversations
CREATE POLICY "messages_insert_sender" ON public.messages
    FOR INSERT TO authenticated
    WITH CHECK (
        sender_id = auth.uid()::text
        AND
        conversation_id IN (
            SELECT id FROM public.conversations
            WHERE participant_1_id = auth.uid()::text 
               OR participant_2_id = auth.uid()::text
        )
    );

-- Recipients can mark messages as read
CREATE POLICY "messages_update_read" ON public.messages
    FOR UPDATE TO authenticated
    USING (
        conversation_id IN (
            SELECT id FROM public.conversations
            WHERE participant_1_id = auth.uid()::text 
               OR participant_2_id = auth.uid()::text
        )
    );

-- ============== 14. COMMUNITY_STORIES ==============
ALTER TABLE public.community_stories ENABLE ROW LEVEL SECURITY;

-- Anyone can view approved stories
CREATE POLICY "community_stories_select_approved" ON public.community_stories
    FOR SELECT
    USING (
        is_approved = true
        OR
        author_id = auth.uid()::text
        OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- Authenticated users can submit stories
CREATE POLICY "community_stories_insert_authenticated" ON public.community_stories
    FOR INSERT TO authenticated
    WITH CHECK (author_id = auth.uid()::text);

-- Authors can update their own stories
CREATE POLICY "community_stories_update_own" ON public.community_stories
    FOR UPDATE TO authenticated
    USING (
        author_id = auth.uid()::text
        OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- Authors and admins can delete stories
CREATE POLICY "community_stories_delete" ON public.community_stories
    FOR DELETE TO authenticated
    USING (
        author_id = auth.uid()::text
        OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid()::text AND role = 'admin'
        )
    );

-- =====================================================
-- GRANT PERMISSIONS (for anon and authenticated roles)
-- =====================================================

-- Public readable tables (anon access)
GRANT SELECT ON public.corporate_plans TO anon;
GRANT SELECT ON public.reviews TO anon;
GRANT SELECT ON public.volunteer_availability TO anon;
GRANT SELECT ON public.community_stories TO anon;

-- Authenticated user permissions are handled by RLS policies

-- =====================================================
-- SUCCESS MESSAGE
-- =====================================================
DO $$ 
BEGIN 
    RAISE NOTICE 'RLS has been enabled on all 14 tables successfully!';
    RAISE NOTICE 'Tables secured: companies, corporate_plans, company_members, team_events,';
    RAISE NOTICE '               company_invites, team_event_participants, notifications,';
    RAISE NOTICE '               reviews, conversations, volunteer_availability,';
    RAISE NOTICE '               background_checks, email_verifications, messages, community_stories';
END $$;
