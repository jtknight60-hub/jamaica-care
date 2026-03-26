import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-disclaimer',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="legal-page" data-testid="disclaimer-page">
      <div class="container py-5">
        <div class="legal-content">
          <h1 class="display-5 fw-bold mb-4">Important Disclaimers</h1>
          <p class="text-muted mb-4">Last Updated: March 2026</p>

          <!-- Emergency Warning -->
          <div class="alert alert-danger mb-5">
            <h4 class="alert-heading"><i class="fas fa-exclamation-triangle me-2"></i>EMERGENCY SERVICES DISCLAIMER</h4>
            <hr>
            <p class="mb-0"><strong>Jamaica Care is NOT an emergency service.</strong></p>
            <p>For medical emergencies, fires, crimes, or immediate danger, contact:</p>
            <ul class="mb-0">
              <li><strong>Police/Fire/Ambulance:</strong> 119</li>
              <li><strong>Police Emergency:</strong> 110</li>
              <li><strong>Fire Department:</strong> 110</li>
            </ul>
            <p class="mt-2 mb-0">Do NOT rely on Jamaica Care for time-sensitive emergencies.</p>
          </div>

          <section class="mb-5">
            <h2><i class="fas fa-hands-helping me-2"></i>Volunteer Services Disclaimer</h2>
            <div class="disclaimer-box">
              <p><strong>Independent Volunteers:</strong> All volunteers on Jamaica Care are independent individuals, NOT employees, agents, or representatives of Jamaica Care.</p>
              <ul>
                <li>We do not supervise, direct, or control volunteer activities</li>
                <li>We do not guarantee the skills, qualifications, or reliability of any volunteer</li>
                <li>We do not conduct background checks beyond basic verification training</li>
                <li>We are not responsible for any actions, omissions, or conduct of volunteers</li>
              </ul>
              <p><strong>Use volunteer services at your own risk.</strong> We recommend meeting in public places when possible and informing someone you trust about your meetings.</p>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-shield-alt me-2"></i>Liability Disclaimer</h2>
            <div class="disclaimer-box">
              <p>Jamaica Care and its owners, officers, employees, and affiliates shall NOT be liable for:</p>
              <ul>
                <li>Any injury, harm, or damage arising from interactions between users and volunteers</li>
                <li>Loss of property, theft, or damage to belongings</li>
                <li>Emotional distress or psychological harm</li>
                <li>Financial losses from transactions conducted through or outside the platform</li>
                <li>Any indirect, incidental, special, or consequential damages</li>
                <li>Service interruptions, errors, or data loss</li>
              </ul>
              <p class="alert alert-warning mt-3">
                <strong>Maximum Liability:</strong> In no event shall our total liability exceed the amount you paid to Jamaica Care in the 12 months preceding the claim.
              </p>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-heartbeat me-2"></i>Medical & Health Disclaimer</h2>
            <div class="disclaimer-box">
              <p><strong>Not Medical Advice:</strong> Jamaica Care does NOT provide medical advice, diagnosis, or treatment.</p>
              <ul>
                <li>Volunteers are NOT medical professionals unless explicitly stated and verified</li>
                <li>Do not rely on volunteers for medical decisions</li>
                <li>Always consult qualified healthcare providers for medical concerns</li>
                <li>Never delay seeking medical attention based on interactions on this platform</li>
              </ul>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-hand-holding-usd me-2"></i>Payment & Donation Disclaimer</h2>
            <div class="disclaimer-box">
              <p><strong>Donations:</strong></p>
              <ul>
                <li>All donations are voluntary and non-refundable</li>
                <li>Jamaica Care is not a registered charity - donations may not be tax-deductible</li>
                <li>Donation funds support platform operations and community programs</li>
              </ul>
              <p><strong>Payments:</strong></p>
              <ul>
                <li>Payments are processed by secure third-party providers (PayPal)</li>
                <li>We do not store complete credit card information</li>
                <li>Transaction fees apply as stated on the platform</li>
                <li>Refunds are processed on a case-by-case basis</li>
              </ul>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-robot me-2"></i>AI Chatbot Disclaimer</h2>
            <div class="disclaimer-box">
              <p>Our AI assistant provides general information and guidance only.</p>
              <ul>
                <li>AI responses are generated automatically and may contain errors</li>
                <li>Do not rely on AI advice for legal, medical, financial, or emergency decisions</li>
                <li>The AI cannot call emergency services or take real-world actions</li>
                <li>Always verify important information with qualified professionals</li>
              </ul>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-map-marker-alt me-2"></i>Location Services Disclaimer</h2>
            <div class="disclaimer-box">
              <p>Location features are provided for convenience only.</p>
              <ul>
                <li>Location accuracy depends on your device and network</li>
                <li>We are not responsible for errors in location data</li>
                <li>Do not rely solely on location services for critical decisions</li>
              </ul>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-balance-scale me-2"></i>Dispute Resolution</h2>
            <div class="disclaimer-box">
              <p>In case of disputes:</p>
              <ul>
                <li>Users should first attempt to resolve issues directly with each other</li>
                <li>Jamaica Care may assist in mediation but is not obligated to do so</li>
                <li>We reserve the right to suspend accounts involved in disputes</li>
                <li>Legal disputes shall be governed by the laws of Jamaica</li>
              </ul>
            </div>
          </section>

          <section class="mb-5">
            <h2><i class="fas fa-check-circle me-2"></i>Acknowledgment</h2>
            <div class="alert alert-success">
              <p class="mb-0">By using Jamaica Care, you acknowledge that you have read, understood, and agree to these disclaimers. You use the platform at your own risk and release Jamaica Care from all liability to the maximum extent permitted by law.</p>
            </div>
          </section>

          <div class="text-center mt-5">
            <a routerLink="/terms" class="btn btn-outline-primary me-2">Terms of Service</a>
            <a routerLink="/privacy" class="btn btn-outline-primary me-2">Privacy Policy</a>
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
    }
    .disclaimer-box {
      background: #f8fafc;
      border-left: 4px solid #3b82f6;
      padding: 1.5rem;
      border-radius: 0 8px 8px 0;
    }
    ul {
      padding-left: 1.5rem;
    }
    li {
      margin-bottom: 0.5rem;
    }
  `]
})
export class DisclaimerComponent {}
