import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-privacy',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="legal-page" data-testid="privacy-page">
      <div class="container py-5">
        <div class="legal-content">
          <h1 class="display-5 fw-bold mb-4">Privacy Policy</h1>
          <p class="text-muted mb-4">Last Updated: March 2024</p>

          <section class="mb-5">
            <h2>1. Introduction</h2>
            <p>Jamaica Care ("we," "our," or "us") respects your privacy and is committed to protecting your personal data. This Privacy Policy explains how we collect, use, disclose, and safeguard your information when you use our platform.</p>
          </section>

          <section class="mb-5">
            <h2>2. Information We Collect</h2>
            <h3>Personal Information:</h3>
            <ul>
              <li>Name, email address, phone number</li>
              <li>Parish/location information</li>
              <li>Profile information and photos</li>
              <li>Payment information (processed securely by third-party providers)</li>
            </ul>
            <h3>Automatically Collected:</h3>
            <ul>
              <li>Device information (browser type, operating system)</li>
              <li>IP address and approximate location</li>
              <li>Usage data (pages visited, features used)</li>
              <li>Cookies and similar tracking technologies</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>3. How We Use Your Information</h2>
            <ul>
              <li>To provide and maintain our services</li>
              <li>To connect users with volunteers in their parish</li>
              <li>To process payments and donations</li>
              <li>To send service-related communications</li>
              <li>To improve our platform and user experience</li>
              <li>To ensure safety and prevent fraud</li>
              <li>To comply with legal obligations</li>
            </ul>
          </section>

          <section class="mb-5">
            <h2>4. Information Sharing</h2>
            <p>We may share your information with:</p>
            <ul>
              <li><strong>Other Users:</strong> Your name, parish, and public profile info may be visible to other users to facilitate connections</li>
              <li><strong>Service Providers:</strong> Payment processors, hosting providers, analytics services</li>
              <li><strong>Legal Requirements:</strong> When required by law or to protect our rights</li>
            </ul>
            <p class="alert alert-info">We do NOT sell your personal information to third parties.</p>
          </section>

          <section class="mb-5">
            <h2>5. Data Security</h2>
            <p>We implement appropriate security measures including:</p>
            <ul>
              <li>Encryption of data in transit (HTTPS/SSL)</li>
              <li>Secure password hashing</li>
              <li>Regular security assessments</li>
              <li>Access controls and authentication</li>
            </ul>
            <p>However, no method of transmission over the Internet is 100% secure. We cannot guarantee absolute security.</p>
          </section>

          <section class="mb-5">
            <h2>6. Your Rights</h2>
            <p>You have the right to:</p>
            <ul>
              <li><strong>Access:</strong> Request a copy of your personal data</li>
              <li><strong>Correction:</strong> Update or correct inaccurate information</li>
              <li><strong>Deletion:</strong> Request deletion of your account and data</li>
              <li><strong>Opt-out:</strong> Unsubscribe from marketing communications</li>
              <li><strong>Data Portability:</strong> Request your data in a portable format</li>
            </ul>
            <p>To exercise these rights, contact us at privacy&#64;jamaicacare.com</p>
          </section>

          <section class="mb-5">
            <h2>7. Cookies</h2>
            <p>We use cookies to:</p>
            <ul>
              <li>Keep you logged in</li>
              <li>Remember your preferences</li>
              <li>Analyze site usage</li>
              <li>Improve our services</li>
            </ul>
            <p>You can control cookies through your browser settings.</p>
          </section>

          <section class="mb-5">
            <h2>8. Children's Privacy</h2>
            <p>Jamaica Care is not intended for users under 18 years of age. We do not knowingly collect personal information from children. If you believe a child has provided us with personal data, please contact us immediately.</p>
          </section>

          <section class="mb-5">
            <h2>9. International Data Transfers</h2>
            <p>Your information may be transferred to and processed in countries other than Jamaica. We ensure appropriate safeguards are in place for such transfers.</p>
          </section>

          <section class="mb-5">
            <h2>10. Changes to This Policy</h2>
            <p>We may update this Privacy Policy from time to time. We will notify you of any changes by posting the new policy on this page and updating the "Last Updated" date.</p>
          </section>

          <section class="mb-5">
            <h2>11. Contact Us</h2>
            <p>For privacy-related questions or concerns:</p>
            <p>Email: privacy&#64;jamaicacare.com<br>
            Address: Kingston, Jamaica</p>
          </section>

          <div class="text-center mt-5">
            <a routerLink="/terms" class="btn btn-outline-primary me-3">Terms of Service</a>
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
    h3 {
      font-size: 1.1rem;
      color: #334155;
      margin-top: 1rem;
      margin-bottom: 0.5rem;
    }
    ul {
      padding-left: 1.5rem;
    }
    li {
      margin-bottom: 0.5rem;
    }
  `]
})
export class PrivacyComponent {}
