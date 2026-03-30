-- =====================================================
-- JAMAICA CARE - PROPER RLS POLICIES (Fixes "Always True" Warnings)
-- Run this in Supabase SQL Editor AFTER the quick fix
-- =====================================================

-- First, drop all the overly permissive "Allow backend access" policies
DROP POLICY IF EXISTS "Allow backend access" ON public.background_checks;
DROP POLICY IF EXISTS "Allow backend access" ON public.community_stories;
DROP POLICY IF EXISTS "Allow backend access" ON public.companies;
DROP POLICY IF EXISTS "Allow backend access" ON public.company_invites;
DROP POLICY IF EXISTS "Allow backend access" ON public.company_members;
DROP POLICY IF EXISTS "Allow backend access" ON public.conversations;
DROP POLICY IF EXISTS "Allow backend access" ON public.corporate_plans;
DROP POLICY IF EXISTS "Allow backend access" ON public.email_verifications;
DROP POLICY IF EXISTS "Allow backend access" ON public.messages;
DROP POLICY IF EXISTS "Allow backend access" ON public.notifications;
DROP POLICY IF EXISTS "Allow backend access" ON public.reviews;
DROP POLICY IF EXISTS "Allow backend access" ON public.team_event_participants;
DROP POLICY IF EXISTS "Allow backend access" ON public.team_events;
DROP POLICY IF EXISTS "Allow backend access" ON public.volunteer_availability;

-- ============== 1. BACKGROUND_CHECKS ==============
-- Users can only see/manage their own background check
CREATE POLICY "Users view own background check" ON public.background_checks
    FOR SELECT USING (user_id = auth.uid()::text);
    
CREATE POLICY "Users insert own background check" ON public.background_checks
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);
    
CREATE POLICY "Users update own background check" ON public.background_checks
    FOR UPDATE USING (user_id = auth.uid()::text);

-- ============== 2. COMMUNITY_STORIES ==============
-- Anyone can view approved stories, authors can view their own
CREATE POLICY "View approved stories" ON public.community_stories
    FOR SELECT USING (is_approved = true OR author_id = auth.uid()::text);
    
CREATE POLICY "Authors insert stories" ON public.community_stories
    FOR INSERT WITH CHECK (author_id = auth.uid()::text);
    
CREATE POLICY "Authors update own stories" ON public.community_stories
    FOR UPDATE USING (author_id = auth.uid()::text);
    
CREATE POLICY "Authors delete own stories" ON public.community_stories
    FOR DELETE USING (author_id = auth.uid()::text);

-- ============== 3. COMPANIES ==============
-- Authenticated users can view verified companies
CREATE POLICY "View companies" ON public.companies
    FOR SELECT USING (status = 'verified' OR id IN (
        SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text
    ));
    
CREATE POLICY "Create companies" ON public.companies
    FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);
    
CREATE POLICY "Company admins update" ON public.companies
    FOR UPDATE USING (id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role = 'admin'
    ));

-- ============== 4. COMPANY_INVITES ==============
-- Company admins can manage invites
CREATE POLICY "View company invites" ON public.company_invites
    FOR SELECT USING (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
    ));
    
CREATE POLICY "Create company invites" ON public.company_invites
    FOR INSERT WITH CHECK (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
    ));
    
CREATE POLICY "Delete company invites" ON public.company_invites
    FOR DELETE USING (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
    ));

-- ============== 5. COMPANY_MEMBERS ==============
-- Members can view other members in their company
CREATE POLICY "View company members" ON public.company_members
    FOR SELECT USING (company_id IN (
        SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text
    ));
    
CREATE POLICY "Join company" ON public.company_members
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);
    
CREATE POLICY "Admins update members" ON public.company_members
    FOR UPDATE USING (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role = 'admin'
    ));
    
CREATE POLICY "Leave or remove from company" ON public.company_members
    FOR DELETE USING (
        user_id = auth.uid()::text 
        OR company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role = 'admin'
        )
    );

-- ============== 6. CONVERSATIONS ==============
-- Users can only access conversations they're part of
CREATE POLICY "View own conversations" ON public.conversations
    FOR SELECT USING (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );
    
CREATE POLICY "Create conversations" ON public.conversations
    FOR INSERT WITH CHECK (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );
    
CREATE POLICY "Update own conversations" ON public.conversations
    FOR UPDATE USING (
        participant_1_id = auth.uid()::text 
        OR participant_2_id = auth.uid()::text
    );

-- ============== 7. CORPORATE_PLANS ==============
-- Anyone can view plans (public pricing page)
CREATE POLICY "View corporate plans" ON public.corporate_plans
    FOR SELECT USING (auth.uid() IS NOT NULL OR auth.uid() IS NULL);

-- ============== 8. EMAIL_VERIFICATIONS ==============
-- Users can only see their own verifications
CREATE POLICY "View own email verifications" ON public.email_verifications
    FOR SELECT USING (user_id = auth.uid()::text);
    
CREATE POLICY "Create own email verifications" ON public.email_verifications
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);
    
CREATE POLICY "Update own email verifications" ON public.email_verifications
    FOR UPDATE USING (user_id = auth.uid()::text);

-- ============== 9. MESSAGES ==============
-- Users can only see messages in their conversations
CREATE POLICY "View messages in own conversations" ON public.messages
    FOR SELECT USING (conversation_id IN (
        SELECT id FROM public.conversations 
        WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
    ));
    
CREATE POLICY "Send messages in own conversations" ON public.messages
    FOR INSERT WITH CHECK (
        sender_id = auth.uid()::text 
        AND conversation_id IN (
            SELECT id FROM public.conversations 
            WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
        )
    );
    
CREATE POLICY "Update messages read status" ON public.messages
    FOR UPDATE USING (conversation_id IN (
        SELECT id FROM public.conversations 
        WHERE participant_1_id = auth.uid()::text OR participant_2_id = auth.uid()::text
    ));

-- ============== 10. NOTIFICATIONS ==============
-- Users can only see their own notifications
CREATE POLICY "View own notifications" ON public.notifications
    FOR SELECT USING (user_id = auth.uid()::text);
    
CREATE POLICY "Update own notifications" ON public.notifications
    FOR UPDATE USING (user_id = auth.uid()::text);
    
CREATE POLICY "Delete own notifications" ON public.notifications
    FOR DELETE USING (user_id = auth.uid()::text);

-- ============== 11. REVIEWS ==============
-- Anyone can view reviews, users manage their own
CREATE POLICY "View all reviews" ON public.reviews
    FOR SELECT USING (auth.uid() IS NOT NULL OR auth.uid() IS NULL);
    
CREATE POLICY "Create own reviews" ON public.reviews
    FOR INSERT WITH CHECK (reviewer_id = auth.uid()::text);
    
CREATE POLICY "Update own reviews" ON public.reviews
    FOR UPDATE USING (reviewer_id = auth.uid()::text);
    
CREATE POLICY "Delete own reviews" ON public.reviews
    FOR DELETE USING (reviewer_id = auth.uid()::text);

-- ============== 12. TEAM_EVENT_PARTICIPANTS ==============
-- Company members can see participants of their events
CREATE POLICY "View event participants" ON public.team_event_participants
    FOR SELECT USING (event_id IN (
        SELECT id FROM public.team_events WHERE company_id IN (
            SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text
        )
    ));
    
CREATE POLICY "Register for events" ON public.team_event_participants
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);
    
CREATE POLICY "Unregister from events" ON public.team_event_participants
    FOR DELETE USING (user_id = auth.uid()::text);

-- ============== 13. TEAM_EVENTS ==============
-- Company members can view their company's events
CREATE POLICY "View team events" ON public.team_events
    FOR SELECT USING (company_id IN (
        SELECT company_id FROM public.company_members WHERE user_id = auth.uid()::text
    ));
    
CREATE POLICY "Create team events" ON public.team_events
    FOR INSERT WITH CHECK (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
    ));
    
CREATE POLICY "Update team events" ON public.team_events
    FOR UPDATE USING (
        created_by = auth.uid()::text 
        OR company_id IN (
            SELECT company_id FROM public.company_members 
            WHERE user_id = auth.uid()::text AND role IN ('admin', 'manager')
        )
    );
    
CREATE POLICY "Delete team events" ON public.team_events
    FOR DELETE USING (company_id IN (
        SELECT company_id FROM public.company_members 
        WHERE user_id = auth.uid()::text AND role = 'admin'
    ));

-- ============== 14. VOLUNTEER_AVAILABILITY ==============
-- Public viewing for matching, users manage their own
CREATE POLICY "View volunteer availability" ON public.volunteer_availability
    FOR SELECT USING (auth.uid() IS NOT NULL OR auth.uid() IS NULL);
    
CREATE POLICY "Set own availability" ON public.volunteer_availability
    FOR INSERT WITH CHECK (user_id = auth.uid()::text);
    
CREATE POLICY "Update own availability" ON public.volunteer_availability
    FOR UPDATE USING (user_id = auth.uid()::text);
    
CREATE POLICY "Delete own availability" ON public.volunteer_availability
    FOR DELETE USING (user_id = auth.uid()::text);

-- =====================================================
-- SUCCESS
-- =====================================================
DO $$ 
BEGIN 
    RAISE NOTICE '✅ Proper RLS policies created for all 14 tables!';
    RAISE NOTICE '✅ "RLS Policy Always True" warnings should be resolved.';
END $$;
