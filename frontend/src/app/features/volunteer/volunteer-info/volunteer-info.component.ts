import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-volunteer-info',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="volunteer-info-page" data-testid="volunteer-info-page">
      <!-- Hero -->
      <section class="hero">
        <div class="hero-content">
          <div class="hero-badge">
            <i class="fas fa-heart"></i>
            100% Free
          </div>
          <h1>Become a Volunteer</h1>
          <p>No fees. No subscriptions. Just you making a difference in someone's life across Jamaica.</p>
          <div class="hero-cta">
            <a routerLink="/register" class="btn-primary-cta" data-testid="signup-btn">
              <i class="fas fa-user-plus"></i>
              Sign Up Free
            </a>
            <a routerLink="/login" class="btn-secondary-cta" data-testid="login-btn">
              Already have an account? Login
            </a>
          </div>
        </div>
        <div class="hero-stats">
          <div class="stat">
            <div class="stat-number">200+</div>
            <div class="stat-label">Active Volunteers</div>
          </div>
          <div class="stat">
            <div class="stat-number">500+</div>
            <div class="stat-label">People Helped</div>
          </div>
          <div class="stat">
            <div class="stat-number">14</div>
            <div class="stat-label">Parishes Covered</div>
          </div>
        </div>
      </section>

      <!-- How It Works -->
      <section class="how-it-works">
        <h2>How Volunteering Works</h2>
        <p class="section-subtitle">Simple steps to start making a difference</p>
        
        <div class="steps-grid">
          <div class="step-card">
            <div class="step-number">1</div>
            <div class="step-icon"><i class="fas fa-user-plus"></i></div>
            <h3>Sign Up Free</h3>
            <p>Create your account in under 2 minutes. Select "Volunteer" as your role and choose your parish.</p>
          </div>
          
          <div class="step-card">
            <div class="step-number">2</div>
            <div class="step-icon"><i class="fas fa-search"></i></div>
            <h3>Find Help Requests</h3>
            <p>Browse requests from people in your area who need assistance - groceries, transportation, companionship, and more.</p>
          </div>
          
          <div class="step-card">
            <div class="step-number">3</div>
            <div class="step-icon"><i class="fas fa-hand-holding-heart"></i></div>
            <h3>Offer to Help</h3>
            <p>Click "Offer to Help" on any request you can assist with. The person will be notified and can accept your offer.</p>
          </div>
          
          <div class="step-card">
            <div class="step-number">4</div>
            <div class="step-icon"><i class="fas fa-star"></i></div>
            <h3>Earn Points & Badges</h3>
            <p>Complete requests to earn points, climb the leaderboard, and unlock badges. Recognition for your good deeds!</p>
          </div>
        </div>
      </section>

      <!-- What You Can Help With -->
      <section class="help-categories">
        <h2>What You Can Help With</h2>
        <p class="section-subtitle">Choose the areas where you want to make an impact</p>
        
        <div class="categories-grid">
          <div class="category-card">
            <i class="fas fa-shopping-cart"></i>
            <h4>Groceries & Errands</h4>
            <p>Help with shopping, picking up prescriptions, or running errands</p>
          </div>
          <div class="category-card">
            <i class="fas fa-car"></i>
            <h4>Transportation</h4>
            <p>Drive someone to appointments, church, or social activities</p>
          </div>
          <div class="category-card">
            <i class="fas fa-home"></i>
            <h4>Home Help</h4>
            <p>Assist with cleaning, organizing, or small home repairs</p>
          </div>
          <div class="category-card">
            <i class="fas fa-users"></i>
            <h4>Companionship</h4>
            <p>Spend time with someone who needs company or conversation</p>
          </div>
          <div class="category-card">
            <i class="fas fa-laptop"></i>
            <h4>Technology Help</h4>
            <p>Assist with phones, computers, or online services</p>
          </div>
          <div class="category-card">
            <i class="fas fa-heartbeat"></i>
            <h4>Medical Support</h4>
            <p>Accompany to medical appointments or help with medications</p>
          </div>
        </div>
      </section>

      <!-- Benefits -->
      <section class="benefits">
        <div class="benefits-content">
          <h2>What You Get (All Free!)</h2>
          <div class="benefits-grid">
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Volunteer Dashboard</h4>
                <p>Track your requests, hours, and impact all in one place</p>
              </div>
            </div>
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Points & Leaderboard</h4>
                <p>Earn points for helping and see how you rank in your parish</p>
              </div>
            </div>
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Badges & Recognition</h4>
                <p>Unlock badges for milestones like "First Help" and "10 Requests"</p>
              </div>
            </div>
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Direct Messaging</h4>
                <p>Chat directly with people you're helping to coordinate</p>
              </div>
            </div>
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Notifications</h4>
                <p>Get alerts when new requests match your skills and location</p>
              </div>
            </div>
            <div class="benefit-item">
              <i class="fas fa-check-circle"></i>
              <div>
                <h4>Verified Badge</h4>
                <p>Complete verification to show you're a trusted volunteer</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- FAQ -->
      <section class="faq">
        <h2>Common Questions</h2>
        <div class="faq-grid">
          <div class="faq-item">
            <h4><i class="fas fa-question-circle"></i> Is it really free?</h4>
            <p>Yes! 100% free. We have optional premium features for power users, but regular volunteering is completely free.</p>
          </div>
          <div class="faq-item">
            <h4><i class="fas fa-question-circle"></i> Do I need any qualifications?</h4>
            <p>No special qualifications needed. Just a willingness to help and some free time. For medical assistance, we may ask for verification.</p>
          </div>
          <div class="faq-item">
            <h4><i class="fas fa-question-circle"></i> How much time do I need to commit?</h4>
            <p>As much or as little as you want! Help with one request a month or several a week - it's completely up to you.</p>
          </div>
          <div class="faq-item">
            <h4><i class="fas fa-question-circle"></i> Can I volunteer in any parish?</h4>
            <p>Yes! While we match you primarily with requests in your parish, you can help anywhere in Jamaica.</p>
          </div>
        </div>
      </section>

      <!-- Final CTA -->
      <section class="final-cta">
        <div class="cta-content">
          <h2>Ready to Make a Difference?</h2>
          <p>Join hundreds of Jamaicans who are helping their communities every day.</p>
          <a routerLink="/register" class="btn-final-cta" data-testid="final-signup-btn">
            <i class="fas fa-heart"></i>
            Start Volunteering Today
          </a>
          <p class="cta-note">Free forever. No credit card required.</p>
        </div>
      </section>
    </div>
  `,
  styles: [`
    .volunteer-info-page {
      min-height: 100vh;
      background: var(--bg-primary);
    }

    /* Hero */
    .hero {
      background: linear-gradient(135deg, #059669 0%, #10b981 50%, #34d399 100%);
      padding: 100px 24px 80px;
      text-align: center;
      color: white;
    }

    .hero-content {
      max-width: 700px;
      margin: 0 auto;
    }

    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(255, 255, 255, 0.2);
      padding: 8px 20px;
      border-radius: 20px;
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 24px;
    }

    .hero h1 {
      font-size: 48px;
      font-weight: 800;
      margin: 0 0 16px;
    }

    .hero p {
      font-size: 20px;
      opacity: 0.9;
      margin: 0 0 32px;
      line-height: 1.6;
    }

    .hero-cta {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 16px;
    }

    .btn-primary-cta {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      background: white;
      color: #059669;
      padding: 16px 40px;
      border-radius: 12px;
      font-size: 18px;
      font-weight: 700;
      text-decoration: none;
      transition: all 0.3s ease;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
    }

    .btn-primary-cta:hover {
      transform: translateY(-3px);
      box-shadow: 0 15px 40px rgba(0, 0, 0, 0.2);
      color: #047857;
    }

    .btn-secondary-cta {
      color: rgba(255, 255, 255, 0.9);
      text-decoration: none;
      font-size: 15px;
    }

    .btn-secondary-cta:hover {
      color: white;
      text-decoration: underline;
    }

    .hero-stats {
      display: flex;
      justify-content: center;
      gap: 60px;
      margin-top: 60px;
      padding-top: 40px;
      border-top: 1px solid rgba(255, 255, 255, 0.2);
    }

    .stat {
      text-align: center;
    }

    .stat-number {
      font-size: 36px;
      font-weight: 800;
    }

    .stat-label {
      font-size: 14px;
      opacity: 0.8;
    }

    /* How It Works */
    .how-it-works {
      padding: 80px 24px;
      text-align: center;
      max-width: 1100px;
      margin: 0 auto;
    }

    .how-it-works h2 {
      color: var(--text-primary);
      font-size: 36px;
      font-weight: 700;
      margin: 0 0 8px;
    }

    .section-subtitle {
      color: var(--text-secondary);
      font-size: 18px;
      margin: 0 0 48px;
    }

    .steps-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 24px;
    }

    .step-card {
      background: var(--bg-secondary);
      border-radius: 20px;
      padding: 32px 24px;
      position: relative;
      border: 1px solid var(--border-color);
    }

    .step-number {
      position: absolute;
      top: -16px;
      left: 24px;
      width: 32px;
      height: 32px;
      background: linear-gradient(135deg, #059669, #10b981);
      color: white;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 14px;
    }

    .step-icon {
      width: 64px;
      height: 64px;
      background: rgba(16, 185, 129, 0.1);
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 20px;
    }

    .step-icon i {
      font-size: 28px;
      color: #10b981;
    }

    .step-card h3 {
      color: var(--text-primary);
      font-size: 18px;
      font-weight: 700;
      margin: 0 0 12px;
    }

    .step-card p {
      color: var(--text-secondary);
      font-size: 14px;
      line-height: 1.6;
      margin: 0;
    }

    /* Categories */
    .help-categories {
      padding: 80px 24px;
      background: var(--bg-secondary);
      text-align: center;
    }

    .help-categories h2 {
      color: var(--text-primary);
      font-size: 36px;
      font-weight: 700;
      margin: 0 0 8px;
    }

    .categories-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 24px;
      max-width: 1000px;
      margin: 0 auto;
    }

    .category-card {
      background: var(--bg-primary);
      border-radius: 16px;
      padding: 32px 24px;
      text-align: center;
      border: 1px solid var(--border-color);
      transition: all 0.3s ease;
    }

    .category-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }

    .category-card i {
      font-size: 36px;
      color: #10b981;
      margin-bottom: 16px;
    }

    .category-card h4 {
      color: var(--text-primary);
      font-size: 18px;
      font-weight: 700;
      margin: 0 0 8px;
    }

    .category-card p {
      color: var(--text-secondary);
      font-size: 14px;
      margin: 0;
    }

    /* Benefits */
    .benefits {
      padding: 80px 24px;
      max-width: 900px;
      margin: 0 auto;
    }

    .benefits h2 {
      color: var(--text-primary);
      font-size: 36px;
      font-weight: 700;
      text-align: center;
      margin: 0 0 48px;
    }

    .benefits-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 24px;
    }

    .benefit-item {
      display: flex;
      gap: 16px;
      padding: 20px;
      background: var(--bg-secondary);
      border-radius: 12px;
      border: 1px solid var(--border-color);
    }

    .benefit-item i {
      font-size: 24px;
      color: #10b981;
      flex-shrink: 0;
    }

    .benefit-item h4 {
      color: var(--text-primary);
      font-size: 16px;
      font-weight: 700;
      margin: 0 0 4px;
    }

    .benefit-item p {
      color: var(--text-secondary);
      font-size: 14px;
      margin: 0;
    }

    /* FAQ */
    .faq {
      padding: 80px 24px;
      background: var(--bg-secondary);
      text-align: center;
    }

    .faq h2 {
      color: var(--text-primary);
      font-size: 36px;
      font-weight: 700;
      margin: 0 0 48px;
    }

    .faq-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 24px;
      max-width: 900px;
      margin: 0 auto;
      text-align: left;
    }

    .faq-item {
      background: var(--bg-primary);
      border-radius: 16px;
      padding: 24px;
      border: 1px solid var(--border-color);
    }

    .faq-item h4 {
      color: var(--text-primary);
      font-size: 16px;
      font-weight: 700;
      margin: 0 0 12px;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .faq-item h4 i {
      color: #10b981;
    }

    .faq-item p {
      color: var(--text-secondary);
      font-size: 14px;
      line-height: 1.6;
      margin: 0;
    }

    /* Final CTA */
    .final-cta {
      padding: 100px 24px;
      background: linear-gradient(135deg, #059669 0%, #10b981 100%);
      text-align: center;
      color: white;
    }

    .cta-content {
      max-width: 600px;
      margin: 0 auto;
    }

    .final-cta h2 {
      font-size: 36px;
      font-weight: 700;
      margin: 0 0 16px;
    }

    .final-cta > p {
      font-size: 18px;
      opacity: 0.9;
      margin: 0 0 32px;
    }

    .btn-final-cta {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      background: white;
      color: #059669;
      padding: 18px 48px;
      border-radius: 12px;
      font-size: 20px;
      font-weight: 700;
      text-decoration: none;
      transition: all 0.3s ease;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
    }

    .btn-final-cta:hover {
      transform: translateY(-3px);
      box-shadow: 0 15px 40px rgba(0, 0, 0, 0.2);
      color: #047857;
    }

    .cta-note {
      margin-top: 16px;
      font-size: 14px;
      opacity: 0.8;
    }

    /* Responsive */
    @media (max-width: 900px) {
      .hero h1 {
        font-size: 36px;
      }

      .hero-stats {
        flex-wrap: wrap;
        gap: 30px;
      }

      .steps-grid {
        grid-template-columns: repeat(2, 1fr);
      }

      .categories-grid {
        grid-template-columns: repeat(2, 1fr);
      }

      .benefits-grid, .faq-grid {
        grid-template-columns: 1fr;
      }
    }

    @media (max-width: 600px) {
      .steps-grid, .categories-grid {
        grid-template-columns: 1fr;
      }
    }
  `]
})
export class VolunteerInfoComponent {}
