-- PART 2: CREATE NEW POLICIES (Run this AFTER Part 1)
-- Copy and paste this into Supabase SQL Editor and run it

-- 1. BACKGROUND_CHECKS
CREATE POLICY "bg_sel" ON public.background_checks FOR SELECT USING (user_id = (select auth.uid())::text);
CREATE POLICY "bg_ins" ON public.background_checks FOR INSERT WITH CHECK (user_id = (select auth.uid())::text);
CREATE POLICY "bg_upd" ON public.background_checks FOR UPDATE USING (user_id = (select auth.uid())::text);

-- 2. COMMUNITY_STORIES
CREATE POLICY "cs_sel" ON public.community_stories FOR SELECT USING (is_approved = true OR author_id = (select auth.uid())::text);
CREATE POLICY "cs_ins" ON public.community_stories FOR INSERT WITH CHECK (author_id = (select auth.uid())::text);
CREATE POLICY "cs_upd" ON public.community_stories FOR UPDATE USING (author_id = (select auth.uid())::text);
CREATE POLICY "cs_del" ON public.community_stories FOR DELETE USING (author_id = (select auth.uid())::text);

-- 3. COMPANIES
CREATE POLICY "co_sel" ON public.companies FOR SELECT USING (
    status = 'verified' OR id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text)
);
CREATE POLICY "co_ins" ON public.companies FOR INSERT WITH CHECK ((select auth.uid()) IS NOT NULL);
CREATE POLICY "co_upd" ON public.companies FOR UPDATE USING (
    id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role = 'admin')
);

-- 4. COMPANY_INVITES
CREATE POLICY "ci_sel" ON public.company_invites FOR SELECT USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "ci_ins" ON public.company_invites FOR INSERT WITH CHECK (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "ci_del" ON public.company_invites FOR DELETE USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role IN ('admin', 'manager'))
);

-- 5. COMPANY_MEMBERS
CREATE POLICY "cm_sel" ON public.company_members FOR SELECT USING (
    company_id IN (SELECT cm2.company_id FROM public.company_members cm2 WHERE cm2.user_id = (select auth.uid())::text)
);
CREATE POLICY "cm_ins" ON public.company_members FOR INSERT WITH CHECK (user_id = (select auth.uid())::text);
CREATE POLICY "cm_upd" ON public.company_members FOR UPDATE USING (
    company_id IN (SELECT cm2.company_id FROM public.company_members cm2 WHERE cm2.user_id = (select auth.uid())::text AND cm2.role = 'admin')
);
CREATE POLICY "cm_del" ON public.company_members FOR DELETE USING (
    user_id = (select auth.uid())::text OR company_id IN (SELECT cm2.company_id FROM public.company_members cm2 WHERE cm2.user_id = (select auth.uid())::text AND cm2.role = 'admin')
);

-- 6. CONVERSATIONS
CREATE POLICY "cv_sel" ON public.conversations FOR SELECT USING (
    participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text
);
CREATE POLICY "cv_ins" ON public.conversations FOR INSERT WITH CHECK (
    participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text
);
CREATE POLICY "cv_upd" ON public.conversations FOR UPDATE USING (
    participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text
);

-- 7. CORPORATE_PLANS (public read)
CREATE POLICY "cp_sel" ON public.corporate_plans FOR SELECT USING (true);

-- 8. EMAIL_VERIFICATIONS
CREATE POLICY "ev_sel" ON public.email_verifications FOR SELECT USING (user_id = (select auth.uid())::text);
CREATE POLICY "ev_ins" ON public.email_verifications FOR INSERT WITH CHECK (user_id = (select auth.uid())::text);
CREATE POLICY "ev_upd" ON public.email_verifications FOR UPDATE USING (user_id = (select auth.uid())::text);

-- 9. MESSAGES
CREATE POLICY "ms_sel" ON public.messages FOR SELECT USING (
    conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text)
);
CREATE POLICY "ms_ins" ON public.messages FOR INSERT WITH CHECK (
    sender_id = (select auth.uid())::text AND conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text)
);
CREATE POLICY "ms_upd" ON public.messages FOR UPDATE USING (
    conversation_id IN (SELECT id FROM public.conversations WHERE participant_1_id = (select auth.uid())::text OR participant_2_id = (select auth.uid())::text)
);

-- 10. NOTIFICATIONS
CREATE POLICY "nf_sel" ON public.notifications FOR SELECT USING (user_id = (select auth.uid())::text);
CREATE POLICY "nf_upd" ON public.notifications FOR UPDATE USING (user_id = (select auth.uid())::text);
CREATE POLICY "nf_del" ON public.notifications FOR DELETE USING (user_id = (select auth.uid())::text);

-- 11. REVIEWS (public read)
CREATE POLICY "rv_sel" ON public.reviews FOR SELECT USING (true);
CREATE POLICY "rv_ins" ON public.reviews FOR INSERT WITH CHECK (reviewer_id = (select auth.uid())::text);
CREATE POLICY "rv_upd" ON public.reviews FOR UPDATE USING (reviewer_id = (select auth.uid())::text);
CREATE POLICY "rv_del" ON public.reviews FOR DELETE USING (reviewer_id = (select auth.uid())::text);

-- 12. TEAM_EVENT_PARTICIPANTS
CREATE POLICY "tp_sel" ON public.team_event_participants FOR SELECT USING (
    event_id IN (SELECT id FROM public.team_events WHERE company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text))
);
CREATE POLICY "tp_ins" ON public.team_event_participants FOR INSERT WITH CHECK (user_id = (select auth.uid())::text);
CREATE POLICY "tp_del" ON public.team_event_participants FOR DELETE USING (user_id = (select auth.uid())::text);

-- 13. TEAM_EVENTS
CREATE POLICY "te_sel" ON public.team_events FOR SELECT USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text)
);
CREATE POLICY "te_ins" ON public.team_events FOR INSERT WITH CHECK (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "te_upd" ON public.team_events FOR UPDATE USING (
    created_by = (select auth.uid())::text OR company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role IN ('admin', 'manager'))
);
CREATE POLICY "te_del" ON public.team_events FOR DELETE USING (
    company_id IN (SELECT company_id FROM public.company_members WHERE user_id = (select auth.uid())::text AND role = 'admin')
);

-- 14. VOLUNTEER_AVAILABILITY (public read)
CREATE POLICY "va_sel" ON public.volunteer_availability FOR SELECT USING (true);
CREATE POLICY "va_ins" ON public.volunteer_availability FOR INSERT WITH CHECK (user_id = (select auth.uid())::text);
CREATE POLICY "va_upd" ON public.volunteer_availability FOR UPDATE USING (user_id = (select auth.uid())::text);
CREATE POLICY "va_del" ON public.volunteer_availability FOR DELETE USING (user_id = (select auth.uid())::text);

SELECT 'All policies created successfully!' as status;
