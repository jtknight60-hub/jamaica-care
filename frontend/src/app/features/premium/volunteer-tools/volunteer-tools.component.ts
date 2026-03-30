import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-volunteer-tools',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="tools-page" data-testid="volunteer-tools-page">
      <!-- Hero -->
      <section class="hero">
        <div class="hero-content">
          <div class="hero-badge">
            <i class="fas fa-rocket"></i>
            Premium Tools
          </div>
          <h1>Supercharge Your Volunteering</h1>
          <p>Get priority matching, advanced analytics, and exclusive features to maximize your impact in the community.</p>
        </div>
      </section>

      <!-- Current Plan Banner -->
      <section class="current-plan" *ngIf="currentPlan !== 'basic'">
        <div class="plan-banner">
          <div class="plan-info">
            <i class="fas fa-crown"></i>
            <div>
              <strong>You're on {{ currentPlan | titlecase }} Plan</strong>
              <span>{{ daysRemaining }} days remaining</span>
            </div>
          </div>
          <button class="manage-btn" routerLink="/profile">Manage Subscription</button>
        </div>
      </section>

      <!-- Pricing Plans -->
      <section class="pricing-section">
        <div class="pricing-header">
          <h2>Choose Your Plan</h2>
          <div class="billing-toggle">
            <button [class.active]="!isYearly" (click)="isYearly = false">Monthly</button>
            <button [class.active]="isYearly" (click)="isYearly = true">
              Yearly <span class="save-badge">Save 20%</span>
            </button>
          </div>
        </div>

        <div class="plans-grid">
          <!-- Basic Plan -->
          <div class="plan-card" [class.current]="currentPlan === 'basic'">
            <div class="plan-header">
              <h3>Basic</h3>
              <div class="plan-price">
                <span class="amount">Free</span>
              </div>
              <p class="plan-desc">Great for getting started</p>
            </div>
            <ul class="plan-features">
              <li><i class="fas fa-check"></i> Standard volunteer matching</li>
              <li><i class="fas fa-check"></i> Basic notifications</li>
              <li><i class="fas fa-check"></i> Community access</li>
              <li><i class="fas fa-check"></i> Help request visibility</li>
              <li class="disabled"><i class="fas fa-times"></i> Priority matching</li>
              <li class="disabled"><i class="fas fa-times"></i> Analytics dashboard</li>
              <li class="disabled"><i class="fas fa-times"></i> Advanced scheduling</li>
            </ul>
            <button class="plan-btn basic" [disabled]="currentPlan === 'basic'">
              {{ currentPlan === 'basic' ? 'Current Plan' : 'Downgrade' }}
            </button>
          </div>

          <!-- Pro Plan -->
          <div class="plan-card featured" [class.current]="currentPlan === 'pro'">
            <div class="featured-badge">Most Popular</div>
            <div class="plan-header">
              <h3>Pro</h3>
              <div class="plan-price">
                <span class="currency">$</span>
                <span class="amount">{{ isYearly ? '95.90' : '9.99' }}</span>
                <span class="period">/{{ isYearly ? 'year' : 'month' }}</span>
              </div>
              <p class="plan-desc">For dedicated volunteers</p>
            </div>
            <ul class="plan-features">
              <li><i class="fas fa-check"></i> Everything in Basic</li>
              <li class="highlight"><i class="fas fa-bolt"></i> Priority matching</li>
              <li class="highlight"><i class="fas fa-calendar-alt"></i> Advanced scheduling</li>
              <li class="highlight"><i class="fas fa-chart-bar"></i> Analytics dashboard</li>
              <li><i class="fas fa-check"></i> Custom availability</li>
              <li><i class="fas fa-check"></i> Direct message priority</li>
              <li class="disabled"><i class="fas fa-times"></i> Featured profile</li>
            </ul>
            <button 
              class="plan-btn pro"
              [disabled]="currentPlan === 'pro' || isProcessing"
              (click)="subscribe('pro')"
              data-testid="subscribe-pro">
              <span *ngIf="!isProcessing">
                {{ currentPlan === 'pro' ? 'Current Plan' : 'Upgrade to Pro' }}
              </span>
              <span *ngIf="isProcessing"><i class="fas fa-spinner fa-spin"></i></span>
            </button>
          </div>

          <!-- Elite Plan -->
          <div class="plan-card elite" [class.current]="currentPlan === 'elite'">
            <div class="plan-header">
              <h3>Elite</h3>
              <div class="plan-price">
                <span class="currency">$</span>
                <span class="amount">{{ isYearly ? '191.90' : '19.99' }}</span>
                <span class="period">/{{ isYearly ? 'year' : 'month' }}</span>
              </div>
              <p class="plan-desc">Maximum impact</p>
            </div>
            <ul class="plan-features">
              <li><i class="fas fa-check"></i> Everything in Pro</li>
              <li class="highlight"><i class="fas fa-star"></i> Featured profile</li>
              <li class="highlight"><i class="fas fa-bell"></i> Instant notifications</li>
              <li class="highlight"><i class="fas fa-graduation-cap"></i> Training courses</li>
              <li><i class="fas fa-check"></i> Certificate generation</li>
              <li><i class="fas fa-check"></i> API access</li>
              <li><i class="fas fa-check"></i> Priority support</li>
            </ul>
            <button 
              class="plan-btn elite"
              [disabled]="currentPlan === 'elite' || isProcessing"
              (click)="subscribe('elite')"
              data-testid="subscribe-elite">
              <span *ngIf="!isProcessing">
                {{ currentPlan === 'elite' ? 'Current Plan' : 'Go Elite' }}
              </span>
              <span *ngIf="isProcessing"><i class="fas fa-spinner fa-spin"></i></span>
            </button>
          </div>
        </div>
      </section>

      <!-- Features Comparison -->
      <section class="comparison-section">
        <h2>Feature Comparison</h2>
        <div class="comparison-table">
          <div class="table-header">
            <div class="feature-name">Feature</div>
            <div class="plan-col">Basic</div>
            <div class="plan-col featured">Pro</div>
            <div class="plan-col">Elite</div>
          </div>
          <div class="table-row" *ngFor="let feature of comparisonFeatures">
            <div class="feature-name">
              <i [class]="feature.icon"></i>
              {{ feature.name }}
            </div>
            <div class="plan-col">
              <i *ngIf="feature.basic" class="fas fa-check yes"></i>
              <i *ngIf="!feature.basic" class="fas fa-times no"></i>
            </div>
            <div class="plan-col featured">
              <i *ngIf="feature.pro" class="fas fa-check yes"></i>
              <i *ngIf="!feature.pro" class="fas fa-times no"></i>
            </div>
            <div class="plan-col">
              <i *ngIf="feature.elite" class="fas fa-check yes"></i>
              <i *ngIf="!feature.elite" class="fas fa-times no"></i>
            </div>
          </div>
        </div>
      </section>

      <!-- FAQ -->
      <section class="faq-section">
        <h2>Frequently Asked Questions</h2>
        <div class="faq-grid">
          <div class="faq-item" *ngFor="let faq of faqs">
            <h4>{{ faq.question }}</h4>
            <p>{{ faq.answer }}</p>
          </div>
        </div>
      </section>

      <!-- Success Modal -->
      <div class="modal-overlay" *ngIf="showSuccess" (click)="showSuccess = false">
        <div class="success-modal" (click)="$event.stopPropagation()">
          <div class="success-icon">
            <i class="fas fa-crown"></i>
          </div>
          <h2>Welcome to {{ subscribedPlan | titlecase }}!</h2>
          <p>Your premium features are now active. Time to make an even bigger impact!</p>
          <div class="new-features">
            <h4>You now have access to:</h4>
            <ul>
              <li *ngFor="let feature of getNewFeatures()">
                <i class="fas fa-check-circle"></i> {{ feature }}
              </li>
            </ul>
          </div>
          <button class="close-btn" (click)="showSuccess = false">
            <i class="fas fa-rocket"></i> Let's Go!
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .tools-page {
      min-height: 100vh;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }

    .hero {
      padding: 80px 24px 60px;
      text-align: center;
      background: linear-gradient(135deg, rgba(139, 92, 246, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
    }

    .hero-content {
      max-width: 700px;
      margin: 0 auto;
    }

    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(139, 92, 246, 0.2);
      color: #a78bfa;
      padding: 8px 16px;
      border-radius: 20px;
      font-size: 14px;
      margin-bottom: 20px;
    }

    .hero h1 {
      color: #fff;
      font-size: 42px;
      font-weight: 700;
      margin: 0 0 16px;
    }

    .hero p {
      color: rgba(255, 255, 255, 0.7);
      font-size: 18px;
      line-height: 1.6;
      margin: 0;
    }

    .current-plan {
      padding: 0 24px;
      margin-top: -20px;
    }

    .plan-banner {
      max-width: 800px;
      margin: 0 auto;
      background: linear-gradient(135deg, #8b5cf6, #6366f1);
      border-radius: 16px;
      padding: 20px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .plan-info {
      display: flex;
      align-items: center;
      gap: 16px;
      color: #fff;
    }

    .plan-info i {
      font-size: 28px;
    }

    .plan-info strong {
      display: block;
      font-size: 18px;
    }

    .plan-info span {
      opacity: 0.8;
      font-size: 14px;
    }

    .manage-btn {
      background: rgba(255, 255, 255, 0.2);
      border: none;
      color: #fff;
      padding: 10px 20px;
      border-radius: 8px;
      cursor: pointer;
      transition: background 0.3s;
    }

    .manage-btn:hover {
      background: rgba(255, 255, 255, 0.3);
    }

    .pricing-section {
      padding: 60px 24px;
      max-width: 1200px;
      margin: 0 auto;
    }

    .pricing-header {
      text-align: center;
      margin-bottom: 48px;
    }

    .pricing-header h2 {
      color: #fff;
      font-size: 32px;
      margin: 0 0 24px;
    }

    .billing-toggle {
      display: inline-flex;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 10px;
      padding: 4px;
    }

    .billing-toggle button {
      padding: 12px 24px;
      background: transparent;
      border: none;
      color: rgba(255, 255, 255, 0.6);
      font-size: 15px;
      cursor: pointer;
      border-radius: 8px;
      transition: all 0.3s ease;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .billing-toggle button.active {
      background: rgba(139, 92, 246, 0.3);
      color: #fff;
    }

    .save-badge {
      background: #10b981;
      color: #fff;
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 11px;
    }

    .plans-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 24px;
    }

    .plan-card {
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 24px;
      padding: 36px;
      position: relative;
      transition: all 0.3s ease;
    }

    .plan-card:hover {
      transform: translateY(-4px);
      border-color: rgba(139, 92, 246, 0.3);
    }

    .plan-card.featured {
      border-color: #8b5cf6;
      background: rgba(139, 92, 246, 0.1);
    }

    .plan-card.current {
      border-color: #10b981;
    }

    .featured-badge {
      position: absolute;
      top: -12px;
      left: 50%;
      transform: translateX(-50%);
      background: linear-gradient(135deg, #8b5cf6, #6366f1);
      color: #fff;
      padding: 6px 20px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 600;
    }

    .plan-header {
      text-align: center;
      margin-bottom: 28px;
    }

    .plan-header h3 {
      color: #fff;
      font-size: 26px;
      margin: 0 0 16px;
    }

    .plan-price {
      margin-bottom: 8px;
    }

    .plan-price .currency {
      color: rgba(255, 255, 255, 0.6);
      font-size: 20px;
      vertical-align: top;
    }

    .plan-price .amount {
      color: #fff;
      font-size: 48px;
      font-weight: 700;
    }

    .plan-price .period {
      color: rgba(255, 255, 255, 0.5);
      font-size: 15px;
    }

    .plan-desc {
      color: rgba(255, 255, 255, 0.6);
      margin: 0;
      font-size: 14px;
    }

    .plan-features {
      list-style: none;
      padding: 0;
      margin: 0 0 28px;
    }

    .plan-features li {
      padding: 12px 0;
      color: rgba(255, 255, 255, 0.8);
      display: flex;
      align-items: center;
      gap: 12px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }

    .plan-features li i {
      width: 20px;
      color: #10b981;
    }

    .plan-features li.disabled {
      opacity: 0.4;
    }

    .plan-features li.disabled i {
      color: #ef4444;
    }

    .plan-features li.highlight {
      color: #fff;
    }

    .plan-features li.highlight i {
      color: #8b5cf6;
    }

    .plan-btn {
      width: 100%;
      padding: 16px;
      border: none;
      border-radius: 12px;
      font-size: 16px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .plan-btn.basic {
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }

    .plan-btn.pro {
      background: linear-gradient(135deg, #8b5cf6, #6366f1);
      color: #fff;
    }

    .plan-btn.elite {
      background: linear-gradient(135deg, #f59e0b, #f97316);
      color: #fff;
    }

    .plan-btn:hover:not(:disabled) {
      transform: translateY(-2px);
    }

    .plan-btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .comparison-section {
      padding: 60px 24px;
      background: rgba(0, 0, 0, 0.2);
    }

    .comparison-section h2 {
      color: #fff;
      font-size: 28px;
      text-align: center;
      margin: 0 0 40px;
    }

    .comparison-table {
      max-width: 900px;
      margin: 0 auto;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 16px;
      overflow: hidden;
    }

    .table-header, .table-row {
      display: grid;
      grid-template-columns: 2fr 1fr 1fr 1fr;
      padding: 16px 24px;
    }

    .table-header {
      background: rgba(0, 0, 0, 0.3);
      font-weight: 600;
      color: #fff;
    }

    .table-row {
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }

    .table-row:last-child {
      border-bottom: none;
    }

    .feature-name {
      color: rgba(255, 255, 255, 0.8);
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .feature-name i {
      color: #8b5cf6;
      width: 20px;
    }

    .plan-col {
      text-align: center;
      color: rgba(255, 255, 255, 0.7);
    }

    .plan-col.featured {
      background: rgba(139, 92, 246, 0.1);
    }

    .plan-col i.yes {
      color: #10b981;
    }

    .plan-col i.no {
      color: #ef4444;
      opacity: 0.5;
    }

    .faq-section {
      padding: 60px 24px 80px;
      max-width: 900px;
      margin: 0 auto;
    }

    .faq-section h2 {
      color: #fff;
      font-size: 28px;
      text-align: center;
      margin: 0 0 40px;
    }

    .faq-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 24px;
    }

    .faq-item {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 16px;
      padding: 24px;
    }

    .faq-item h4 {
      color: #fff;
      font-size: 16px;
      margin: 0 0 12px;
    }

    .faq-item p {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
      line-height: 1.6;
      margin: 0;
    }

    .modal-overlay {
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.8);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 1000;
    }

    .success-modal {
      background: #1e293b;
      border-radius: 24px;
      padding: 48px;
      text-align: center;
      max-width: 450px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .success-icon {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #8b5cf6, #6366f1);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
    }

    .success-icon i {
      font-size: 40px;
      color: #fff;
    }

    .success-modal h2 {
      color: #fff;
      font-size: 28px;
      margin: 0 0 16px;
    }

    .success-modal > p {
      color: rgba(255, 255, 255, 0.7);
      margin: 0 0 24px;
    }

    .new-features {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
      text-align: left;
    }

    .new-features h4 {
      color: #fff;
      margin: 0 0 12px;
      font-size: 14px;
    }

    .new-features ul {
      list-style: none;
      padding: 0;
      margin: 0;
    }

    .new-features li {
      color: rgba(255, 255, 255, 0.8);
      padding: 6px 0;
      font-size: 14px;
    }

    .new-features li i {
      color: #10b981;
      margin-right: 8px;
    }

    .close-btn {
      padding: 14px 32px;
      background: linear-gradient(135deg, #8b5cf6, #6366f1);
      border: none;
      border-radius: 10px;
      color: #fff;
      font-size: 16px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    @media (max-width: 900px) {
      .plans-grid {
        grid-template-columns: 1fr;
      }

      .faq-grid {
        grid-template-columns: 1fr;
      }

      .table-header, .table-row {
        grid-template-columns: 1.5fr 1fr 1fr 1fr;
        font-size: 14px;
        padding: 12px 16px;
      }
    }
  `]
})
export class VolunteerToolsComponent implements OnInit {
  isYearly = false;
  currentPlan = 'basic';
  daysRemaining = 0;
  isProcessing = false;
  showSuccess = false;
  subscribedPlan = '';

  comparisonFeatures = [
    { name: 'Standard Matching', icon: 'fas fa-search', basic: true, pro: true, elite: true },
    { name: 'Basic Notifications', icon: 'fas fa-bell', basic: true, pro: true, elite: true },
    { name: 'Community Access', icon: 'fas fa-users', basic: true, pro: true, elite: true },
    { name: 'Priority Matching', icon: 'fas fa-bolt', basic: false, pro: true, elite: true },
    { name: 'Advanced Scheduling', icon: 'fas fa-calendar-alt', basic: false, pro: true, elite: true },
    { name: 'Analytics Dashboard', icon: 'fas fa-chart-bar', basic: false, pro: true, elite: true },
    { name: 'Custom Availability', icon: 'fas fa-clock', basic: false, pro: true, elite: true },
    { name: 'Featured Profile', icon: 'fas fa-star', basic: false, pro: false, elite: true },
    { name: 'Instant Notifications', icon: 'fas fa-bolt', basic: false, pro: false, elite: true },
    { name: 'Training Courses', icon: 'fas fa-graduation-cap', basic: false, pro: false, elite: true },
    { name: 'Certificate Generation', icon: 'fas fa-certificate', basic: false, pro: false, elite: true },
    { name: 'API Access', icon: 'fas fa-code', basic: false, pro: false, elite: true }
  ];

  faqs = [
    {
      question: 'Can I cancel anytime?',
      answer: 'Yes! You can cancel your subscription at any time. Your premium features will remain active until the end of your billing period.'
    },
    {
      question: 'What payment methods do you accept?',
      answer: 'We accept all major credit cards, PayPal, and bank transfers for yearly plans.'
    },
    {
      question: 'Is there a free trial?',
      answer: 'New users get a 7-day free trial of Pro features. No credit card required to start.'
    },
    {
      question: 'Can I upgrade or downgrade?',
      answer: 'You can change your plan at any time. Upgrades take effect immediately, and downgrades apply at the next billing cycle.'
    }
  ];

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadCurrentPlan();
  }

  loadCurrentPlan() {
    const token = localStorage.getItem('token');
    if (!token) return;

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    this.http.get<any>(`${environment.apiUrl}/premium/volunteer-tools/my-subscription`, { headers }).subscribe({
      next: (response) => {
        this.currentPlan = response.plan || 'basic';
        this.daysRemaining = response.days_remaining || 0;
      },
      error: () => {
        this.currentPlan = 'basic';
      }
    });
  }

  subscribe(plan: string) {
    const token = localStorage.getItem('token');
    if (!token) {
      this.router.navigate(['/login']);
      return;
    }

    this.isProcessing = true;

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    this.http.post<any>(`${environment.apiUrl}/premium/volunteer-tools/subscribe/${plan}`, {}, { headers }).subscribe({
      next: () => {
        this.isProcessing = false;
        this.subscribedPlan = plan;
        this.currentPlan = plan;
        this.daysRemaining = 30;
        this.showSuccess = true;
      },
      error: () => {
        this.isProcessing = false;
        alert('Failed to subscribe. Please try again.');
      }
    });
  }

  getNewFeatures(): string[] {
    if (this.subscribedPlan === 'pro') {
      return ['Priority Matching', 'Advanced Scheduling', 'Analytics Dashboard', 'Custom Availability'];
    } else if (this.subscribedPlan === 'elite') {
      return ['Featured Profile', 'Instant Notifications', 'Training Courses', 'Certificate Generation', 'API Access'];
    }
    return [];
  }
}
