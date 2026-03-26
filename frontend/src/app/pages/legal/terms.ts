import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-terms',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="legal-page" data-testid="terms-page">
      <div class="container py-5">
        <div class="legal-content">
          <h1 class="display-5 fw-bold mb-4">Terms of Service</h1>
          <p class="text-muted mb-4">Last Updated: March 2026</p>

          <section class="mb-5">
            <h2>1. Acceptance of Terms</h2>
            <p>By accessing or using Jamaica Care ("the Platform"), you agree to be bound by these Terms of Service. If you do not agree to these terms, please do not use our services.</p>
          </section>

          <section class="mb-5">
            <h2>2. Description of Service</h2>
            <p>Jamaica Care is a community-driven platform that connects individuals seeking assistance with volunteers willing to help across Jamaica's 14 parishes. We facilitate connections but do not directly provide assistance services.</p>
          </section>

          <section class="mb-5">
            <h2>3. User Accounts</h2>
            <ul>
              <li>You must be at least 18 years old to create an account</li>
              <li>You are responsible for maintaining the confidentiality of your account</li>
              <li>You agree to provide accurate, current, and complete information</li>
              <li>You are responsible for all activities under your account</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>4. User Conduct</h2>
            <p>Users agree NOT to:</p>
            <ul>
              <li>Use the platform for any unlawful purpose</li>
              <li>Harass, abuse, or harm other users</li>
              <li>Post false, misleading, or fraudulent content</li>
              <li>Impersonate any person or entity</li>
              <li>Interfere with the platform's operation</li>
              <li>Solicit money outside of the platform's payment system</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>5. Volunteer Responsibilities</h2>
            <ul>
              <li>Volunteers act independently and are not employees of Jamaica Care</li>
              <li>Volunteers must complete verification training before offering services</li>
              <li>Volunteers are responsible for their own actions and conduct</li>
              <li>Volunteers must respect the privacy and dignity of those they assist</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>6. Payments & Fees</h2>
            <ul>
              <li>Jamaica Care charges a 5% transaction fee on completed help requests</li>
              <li>Premium subscriptions are billed monthly or annually</li>
              <li>Donations are processed through secure third-party payment providers</li>
              <li>All payments are in USD unless otherwise specified</li>
              <li>Refunds are handled on a case-by-case basis</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>7. Limitation of Liability</h2>
            <p><strong>IMPORTANT:</strong> Jamaica Care is a platform that facilitates connections only. We do not:</p>
            <ul>
              <li>Guarantee the quality, safety, or legality of services provided by volunteers</li>
              <li>Guarantee the accuracy of user profiles or requests</li>
              <li>Assume responsibility for disputes between users and volunteers</li>
              <li>Provide emergency services - always call 119 for emergencies in Jamaica</li>
            </ul>
            <p class="alert alert-warning mt-3">
              <strong>Jamaica Care is NOT a substitute for emergency services.</strong> In case of medical emergencies, fires, or immediate danger, contact Jamaica's emergency services at 119 or 110 immediately.
            </p>
          </section>

          <section class="mb-5">
            <h2>8. Disclaimer of Warranties</h2>
            <p>The Platform is provided "AS IS" without warranties of any kind. We disclaim all warranties, express or implied, including merchantability, fitness for a particular purpose, and non-infringement.</p>
          </section>

          <section class="mb-5">
            <h2>9. Indemnification</h2>
            <p>You agree to indemnify and hold harmless Jamaica Care, its officers, directors, employees, and agents from any claims, damages, losses, or expenses arising from your use of the Platform or violation of these Terms.</p>
          </section>

          <section class="mb-5">
            <h2>10. Termination</h2>
            <p>We reserve the right to suspend or terminate accounts that violate these Terms or for any reason at our discretion. Users may also delete their accounts at any time.</p>
          </section>

          <section class="mb-5">
            <h2>11. Governing Law</h2>
            <p>These Terms shall be governed by and construed in accordance with the laws of Jamaica. Any disputes shall be subject to the exclusive jurisdiction of the courts of Jamaica.</p>
          </section>

          <section class="mb-5">
            <h2>12. Contact Us</h2>
            <p>For questions about these Terms, please contact us at:</p>
            <p>Email: legal&#64;jamaicacare.com<br>
            Address: Kingston, Jamaica</p>
          </section>

          <div class="text-center mt-5">
            <a routerLink="/privacy" class="btn btn-outline-primary me-3">Privacy Policy</a>
            <a routerLink="/" class="btn btn-primary">Back to Home</a>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .legal-page {
      min-height: 100vh;
      background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
      padding-top: 80px;
    }
    .legal-content {
      max-width: 800px;
      margin: 0 auto;
      background: white;
      padding: 3rem;
      border-radius: 16px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
    }
    h2 {
      font-size: 1.5rem;
      color: #1e3a8a;
      margin-bottom: 1rem;
      padding-bottom: 0.5rem;
      border-bottom: 2px solid #e2e8f0;
    }
    ul {
      padding-left: 1.5rem;
    }
    li {
      margin-bottom: 0.5rem;
    }
  `]
})
export class TermsComponent {}
