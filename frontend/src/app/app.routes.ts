import { Routes } from '@angular/router';

import { roleGuard } from './core/guards/role.guard';
import { authGuard } from './core/guards/auth.guard';

export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('./features/home/home').then((m) => m.HomeComponent),
  },
  {
    path: 'home',
    loadComponent: () => import('./features/home/home').then((m) => m.HomeComponent),
  },

  {
    path: 'login',
    loadComponent: () => import('./features/auth/login/login').then((m) => m.LoginComponent),
  },
  {
    path: 'forgot-password',
    loadComponent: () =>
      import('./features/auth/forgot-password/forgot-password').then(
        (m) => m.ForgotPasswordComponent,
      ),
  },

  {
    path: 'register',
    loadComponent: () =>
      import('./features/auth/register/register').then((m) => m.RegisterComponent),
  },
  {
    path: 'google-callback',
    loadComponent: () =>
      import('./features/auth/google-callback/google-callback').then(
        (m) => m.GoogleCallbackComponent,
      ),
  },
  {
    path: 'facebook-callback',
    loadComponent: () =>
      import('./features/auth/facebook-callback/facebook-callback').then(
        (m) => m.FacebookCallbackComponent,
      ),
  },
  // Legacy route - redirect to google-callback
  {
    path: 'social-callback',
    redirectTo: 'google-callback',
    pathMatch: 'full',
  },

  {
    path: 'requests',
    loadComponent: () => import('./features/request/request').then((m) => m.RequestsComponent),
    canActivate: [roleGuard(['user', 'volunteer', 'admin'])],
  },

  {
    path: 'request-details/:id',
    loadComponent: () =>
      import('./features/request-details/request-details').then((m) => m.RequestDetails),
    canActivate: [roleGuard(['user', 'volunteer', 'admin'])],
  },

  {
    path: 'offers',
    loadComponent: () => import('./features/offers/offers').then((m) => m.OffersComponent),
    canActivate: [roleGuard(['user', 'volunteer', 'admin'])],
  },
  {
    path: 'volunteer-offers',
    loadComponent: () =>
      import('./features/volunteer/volunteer-offers/volunteer-offers').then(
        (m) => m.VolunteerOffersComponent,
      ),
    canActivate: [roleGuard(['volunteer', 'admin'])],
  },
  {
    path: 'profile',
    loadComponent: () => import('./pages/profile/profile').then((m) => m.ProfileComponent),
    canActivate: [authGuard],
  },

  {
    path: 'contact',
    loadComponent: () => import('./features/contact/contact').then((m) => m.ContactComponent),
  },
  {
    path: 'volunteer',
    loadComponent: () => import('./features/volunteer/volunteer-info/volunteer-info.component').then((m) => m.VolunteerInfoComponent),
  },
  {
    path: 'community',
    loadComponent: () =>
      import('./features/community/community').then((m) => m.CommunityComponent),
  },

  {
    path: 'privacy',
    loadComponent: () => import('./pages/legal/privacy').then((m) => m.PrivacyComponent),
  },

  {
    path: 'terms',
    loadComponent: () => import('./pages/legal/terms').then((m) => m.TermsComponent),
  },

  {
    path: 'change-password',
    loadComponent: () => import('./pages/change-password/change-password').then((m) => m.ChangePasswordComponent),
    canActivate: [authGuard],
  },

  {
    path: 'notifications',
    loadComponent: () => import('./pages/notification-preferences/notification-preferences').then((m) => m.NotificationPreferencesComponent),
    canActivate: [authGuard],
  },

  {
    path: 'my-impact',
    loadComponent: () => import('./pages/impact-dashboard/impact-dashboard').then((m) => m.ImpactDashboardComponent),
    canActivate: [authGuard],
  },

  {
    path: 'dashboard',
    redirectTo: 'user-dashboard',
    pathMatch: 'full',
  },

  {
    path: 'admin',
    redirectTo: 'admin-dashboard',
    pathMatch: 'full',
  },

  {
    path: 'user-dashboard',
    loadComponent: () =>
      import('./features/user/user-dashboard/user-dashboard').then((m) => m.UserDashboardComponent),
    canActivate: [roleGuard(['user', 'admin'])],
  },

  {
    path: 'volunteer-dashboard',
    loadComponent: () =>
      import('./features/volunteer/volunteer-dashboard/volunteer-dashboard').then(
        (m) => m.VolunteerDashboardComponent,
      ),
    canActivate: [roleGuard(['volunteer', 'admin'])],
  },

  {
    path: 'admin-dashboard',
    loadComponent: () =>
      import('./features/admin/admin-dashboard/admin-dashboard').then(
        (m) => m.AdminDashboardComponent,
      ),
    canActivate: [roleGuard(['admin'])],
  },
  {
    path: 'map',
    redirectTo: 'user-dashboard',
    pathMatch: 'full',
  },
  {
    path: 'location',
    redirectTo: 'user-dashboard',
    pathMatch: 'full',
  },
  {
    path: 'pricing',
    loadComponent: () => import('./pages/pricing/pricing').then((m) => m.PricingComponent),
  },
  {
    path: 'donate',
    loadComponent: () => import('./pages/donate/donate').then((m) => m.DonateComponent),
  },
  {
    path: 'payment/success',
    loadComponent: () => import('./pages/payment-success/payment-success').then((m) => m.PaymentSuccessComponent),
  },
  {
    path: 'payment/cancel',
    redirectTo: 'pricing',
    pathMatch: 'full',
  },
  {
    path: 'donation/success',
    loadComponent: () => import('./pages/payment-success/payment-success').then((m) => m.PaymentSuccessComponent),
  },
  {
    path: 'admin/analytics',
    loadComponent: () => import('./pages/admin-analytics/admin-analytics').then((m) => m.AdminAnalyticsComponent),
    canActivate: [roleGuard(['admin'])],
  },
  // Admin Panel - Manage Premium Features
  {
    path: 'admin/manage-sponsors',
    loadComponent: () => import('./features/admin/manage-sponsors/manage-sponsors.component').then((m) => m.ManageSponsorsComponent),
    canActivate: [roleGuard(['admin'])],
  },
  {
    path: 'admin/manage-badges',
    loadComponent: () => import('./features/admin/manage-badges/manage-badges.component').then((m) => m.ManageBadgesComponent),
    canActivate: [roleGuard(['admin'])],
  },
  {
    path: 'admin/advanced-analytics',
    loadComponent: () => import('./pages/admin-advanced-analytics/admin-advanced-analytics').then((m) => m.AdminAdvancedAnalyticsComponent),
    canActivate: [roleGuard(['admin'])],
  },
  {
    path: 'about',
    loadComponent: () => import('./features/about/about').then((m) => m.AboutComponent),
  },
  {
    path: 'live-map',
    loadComponent: () => import('./features/live-map/live-map').then((m) => m.LiveMapComponent),
    canActivate: [authGuard],
  },
  {
    path: 'volunteer-training',
    loadComponent: () => import('./features/volunteer-training/volunteer-training').then((m) => m.VolunteerTrainingComponent),
    canActivate: [authGuard],
  },
  {
    path: 'leaderboard',
    loadComponent: () => import('./features/leaderboard/leaderboard').then((m) => m.LeaderboardComponent),
  },
  {
    path: 'disclaimer',
    loadComponent: () => import('./pages/legal/disclaimer').then((m) => m.DisclaimerComponent),
  },
  // New routes - In-App Messaging
  {
    path: 'messages',
    loadComponent: () => import('./features/messages/messages').then((m) => m.MessagesComponent),
    canActivate: [authGuard],
  },
  {
    path: 'messages/:conversationId',
    loadComponent: () => import('./features/messages/messages').then((m) => m.MessagesComponent),
    canActivate: [authGuard],
  },
  // Volunteer Calendar
  {
    path: 'volunteer-calendar',
    loadComponent: () => import('./features/volunteer-calendar/volunteer-calendar').then((m) => m.VolunteerCalendarComponent),
    canActivate: [roleGuard(['volunteer', 'admin'])],
  },
  // Background Check
  {
    path: 'background-check',
    loadComponent: () => import('./features/background-check/background-check').then((m) => m.BackgroundCheckComponent),
    canActivate: [roleGuard(['volunteer', 'admin'])],
  },
  // Email Verification
  {
    path: 'verify-email/:token',
    loadComponent: () => import('./pages/verify-email/verify-email').then((m) => m.VerifyEmailComponent),
  },
  // Corporate Volunteer Program
  {
    path: 'corporate',
    loadComponent: () => import('./features/corporate/corporate-dashboard/corporate-dashboard').then((m) => m.CorporateDashboardComponent),
    canActivate: [authGuard],
  },
  {
    path: 'corporate/register',
    loadComponent: () => import('./features/corporate/corporate-register/corporate-register').then((m) => m.CorporateRegisterComponent),
    canActivate: [authGuard],
  },
  {
    path: 'corporate/join',
    loadComponent: () => import('./features/corporate/corporate-join/corporate-join').then((m) => m.CorporateJoinComponent),
    canActivate: [authGuard],
  },
  {
    path: 'corporate/join/:code',
    loadComponent: () => import('./features/corporate/corporate-join/corporate-join').then((m) => m.CorporateJoinComponent),
    canActivate: [authGuard],
  },
  {
    path: 'corporate/leaderboard',
    loadComponent: () => import('./features/corporate/corporate-leaderboard/corporate-leaderboard').then((m) => m.CorporateLeaderboardComponent),
  },
  {
    path: 'corporate/pricing',
    loadComponent: () => import('./features/corporate/corporate-pricing/corporate-pricing').then((m) => m.CorporatePricingComponent),
  },
  // Emergency SOS
  {
    path: 'sos',
    loadComponent: () => import('./features/sos/sos.component').then((m) => m.SosComponent),
    canActivate: [authGuard],
  },
  // Premium Features
  {
    path: 'premium/recurring-donations',
    loadComponent: () => import('./features/premium/recurring-donations/recurring-donations.component').then((m) => m.RecurringDonationsComponent),
    canActivate: [authGuard],
  },
  {
    path: 'premium/sponsor-parish',
    loadComponent: () => import('./features/premium/sponsor-parish/sponsor-parish.component').then((m) => m.SponsorParishComponent),
    canActivate: [authGuard],
  },
  {
    path: 'premium/business-badge',
    loadComponent: () => import('./features/premium/business-badge/business-badge.component').then((m) => m.BusinessBadgeComponent),
    canActivate: [authGuard],
  },
  {
    path: 'premium/volunteer-tools',
    loadComponent: () => import('./features/premium/volunteer-tools/volunteer-tools.component').then((m) => m.VolunteerToolsComponent),
    canActivate: [authGuard],
  },
];
