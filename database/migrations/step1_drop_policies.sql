-- PART 1: DROP ALL POLICIES (Run this first)
-- Copy and paste this into Supabase SQL Editor and run it

DROP POLICY IF EXISTS "Allow backend access" ON public.background_checks;
DROP POLICY IF EXISTS "bg_select" ON public.background_checks;
DROP POLICY IF EXISTS "bg_insert" ON public.background_checks;
DROP POLICY IF EXISTS "bg_update" ON public.background_checks;
DROP POLICY IF EXISTS "Users view own background check" ON public.background_checks;
DROP POLICY IF EXISTS "Users insert own background check" ON public.background_checks;
DROP POLICY IF EXISTS "Users update own background check" ON public.background_checks;

DROP POLICY IF EXISTS "Allow backend access" ON public.community_stories;
DROP POLICY IF EXISTS "stories_select" ON public.community_stories;
DROP POLICY IF EXISTS "stories_insert" ON public.community_stories;
DROP POLICY IF EXISTS "stories_update" ON public.community_stories;
DROP POLICY IF EXISTS "stories_delete" ON public.community_stories;
DROP POLICY IF EXISTS "View approved stories" ON public.community_stories;
DROP POLICY IF EXISTS "Authors insert stories" ON public.community_stories;
DROP POLICY IF EXISTS "Authors update own stories" ON public.community_stories;
DROP POLICY IF EXISTS "Authors delete own stories" ON public.community_stories;

DROP POLICY IF EXISTS "Allow backend access" ON public.companies;
DROP POLICY IF EXISTS "companies_select" ON public.companies;
DROP POLICY IF EXISTS "companies_insert" ON public.companies;
DROP POLICY IF EXISTS "companies_update" ON public.companies;
DROP POLICY IF EXISTS "View companies" ON public.companies;
DROP POLICY IF EXISTS "Create companies" ON public.companies;
DROP POLICY IF EXISTS "Company admins update" ON public.companies;

DROP POLICY IF EXISTS "Allow backend access" ON public.company_invites;
DROP POLICY IF EXISTS "invites_select" ON public.company_invites;
DROP POLICY IF EXISTS "invites_insert" ON public.company_invites;
DROP POLICY IF EXISTS "invites_delete" ON public.company_invites;
DROP POLICY IF EXISTS "View company invites" ON public.company_invites;
DROP POLICY IF EXISTS "Create company invites" ON public.company_invites;
DROP POLICY IF EXISTS "Delete company invites" ON public.company_invites;

DROP POLICY IF EXISTS "Allow backend access" ON public.company_members;
DROP POLICY IF EXISTS "members_select" ON public.company_members;
DROP POLICY IF EXISTS "members_insert" ON public.company_members;
DROP POLICY IF EXISTS "members_update" ON public.company_members;
DROP POLICY IF EXISTS "members_delete" ON public.company_members;
DROP POLICY IF EXISTS "View company members" ON public.company_members;
DROP POLICY IF EXISTS "Join company" ON public.company_members;
DROP POLICY IF EXISTS "Admins update members" ON public.company_members;
DROP POLICY IF EXISTS "Leave or remove from company" ON public.company_members;

DROP POLICY IF EXISTS "Allow backend access" ON public.conversations;
DROP POLICY IF EXISTS "convos_select" ON public.conversations;
DROP POLICY IF EXISTS "convos_insert" ON public.conversations;
DROP POLICY IF EXISTS "convos_update" ON public.conversations;
DROP POLICY IF EXISTS "View own conversations" ON public.conversations;
DROP POLICY IF EXISTS "Create conversations" ON public.conversations;
DROP POLICY IF EXISTS "Update own conversations" ON public.conversations;

DROP POLICY IF EXISTS "Allow backend access" ON public.corporate_plans;
DROP POLICY IF EXISTS "plans_select" ON public.corporate_plans;
DROP POLICY IF EXISTS "View corporate plans" ON public.corporate_plans;

DROP POLICY IF EXISTS "Allow backend access" ON public.email_verifications;
DROP POLICY IF EXISTS "email_ver_select" ON public.email_verifications;
DROP POLICY IF EXISTS "email_ver_insert" ON public.email_verifications;
DROP POLICY IF EXISTS "email_ver_update" ON public.email_verifications;
DROP POLICY IF EXISTS "View own email verifications" ON public.email_verifications;
DROP POLICY IF EXISTS "Create own email verifications" ON public.email_verifications;
DROP POLICY IF EXISTS "Update own email verifications" ON public.email_verifications;

DROP POLICY IF EXISTS "Allow backend access" ON public.messages;
DROP POLICY IF EXISTS "msgs_select" ON public.messages;
DROP POLICY IF EXISTS "msgs_insert" ON public.messages;
DROP POLICY IF EXISTS "msgs_update" ON public.messages;
DROP POLICY IF EXISTS "View messages in own conversations" ON public.messages;
DROP POLICY IF EXISTS "Send messages in own conversations" ON public.messages;
DROP POLICY IF EXISTS "Update messages read status" ON public.messages;

DROP POLICY IF EXISTS "Allow backend access" ON public.notifications;
DROP POLICY IF EXISTS "notif_select" ON public.notifications;
DROP POLICY IF EXISTS "notif_update" ON public.notifications;
DROP POLICY IF EXISTS "notif_delete" ON public.notifications;
DROP POLICY IF EXISTS "View own notifications" ON public.notifications;
DROP POLICY IF EXISTS "Update own notifications" ON public.notifications;
DROP POLICY IF EXISTS "Delete own notifications" ON public.notifications;

DROP POLICY IF EXISTS "Allow backend access" ON public.reviews;
DROP POLICY IF EXISTS "reviews_select" ON public.reviews;
DROP POLICY IF EXISTS "reviews_insert" ON public.reviews;
DROP POLICY IF EXISTS "reviews_update" ON public.reviews;
DROP POLICY IF EXISTS "reviews_delete" ON public.reviews;
DROP POLICY IF EXISTS "View all reviews" ON public.reviews;
DROP POLICY IF EXISTS "Create own reviews" ON public.reviews;
DROP POLICY IF EXISTS "Update own reviews" ON public.reviews;
DROP POLICY IF EXISTS "Delete own reviews" ON public.reviews;

DROP POLICY IF EXISTS "Allow backend access" ON public.team_event_participants;
DROP POLICY IF EXISTS "participants_select" ON public.team_event_participants;
DROP POLICY IF EXISTS "participants_insert" ON public.team_event_participants;
DROP POLICY IF EXISTS "participants_delete" ON public.team_event_participants;
DROP POLICY IF EXISTS "View event participants" ON public.team_event_participants;
DROP POLICY IF EXISTS "Register for events" ON public.team_event_participants;
DROP POLICY IF EXISTS "Unregister from events" ON public.team_event_participants;

DROP POLICY IF EXISTS "Allow backend access" ON public.team_events;
DROP POLICY IF EXISTS "events_select" ON public.team_events;
DROP POLICY IF EXISTS "events_insert" ON public.team_events;
DROP POLICY IF EXISTS "events_update" ON public.team_events;
DROP POLICY IF EXISTS "events_delete" ON public.team_events;
DROP POLICY IF EXISTS "View team events" ON public.team_events;
DROP POLICY IF EXISTS "Create team events" ON public.team_events;
DROP POLICY IF EXISTS "Update team events" ON public.team_events;
DROP POLICY IF EXISTS "Delete team events" ON public.team_events;

DROP POLICY IF EXISTS "Allow backend access" ON public.volunteer_availability;
DROP POLICY IF EXISTS "avail_select" ON public.volunteer_availability;
DROP POLICY IF EXISTS "avail_insert" ON public.volunteer_availability;
DROP POLICY IF EXISTS "avail_update" ON public.volunteer_availability;
DROP POLICY IF EXISTS "avail_delete" ON public.volunteer_availability;
DROP POLICY IF EXISTS "View volunteer availability" ON public.volunteer_availability;
DROP POLICY IF EXISTS "Set own availability" ON public.volunteer_availability;
DROP POLICY IF EXISTS "Update own availability" ON public.volunteer_availability;
DROP POLICY IF EXISTS "Delete own availability" ON public.volunteer_availability;

SELECT 'All policies dropped!' as status;
