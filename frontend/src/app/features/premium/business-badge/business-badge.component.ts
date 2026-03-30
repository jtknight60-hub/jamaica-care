import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-business-badge',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="badge-page" data-testid="business-badge-page">
      <!-- Hero -->
      <section class="hero">
        <div class="hero-content">
          <div class="verified-icon">
            <i class="fas fa-check-circle"></i>
          </div>
          <h1>Verified Business Badge</h1>
          <p>Build trust with the Jamaica Care community. Show customers and partners that your business is verified and committed to social impact.</p>
        </div>
      </section>

      <!-- Badge Tiers -->
      <section class="tiers-section">
        <h2>Choose Your Badge Level</h2>
        <div class="tiers-grid">
          <div 
            *ngFor="let badge of badgeTiers"
            class="tier-card"
            [class.selected]="selectedBadge === badge.id"
            [class.featured]="badge.featured"
            (click)="selectedBadge = badge.id"
            [attr.data-testid]="'badge-' + badge.id">
            <div class="featured-tag" *ngIf="badge.featured">Best Value</div>
            <div class="badge-icon" [style.background]="badge.gradient">
              <i class="fas fa-shield-alt"></i>
            </div>
            <h3>{{ badge.name }}</h3>
            <div class="badge-price">
              <span class="currency">$</span>
              <span class="amount">{{ badge.price }}</span>
              <span class="period">/year</span>
            </div>
            <p class="badge-desc">{{ badge.description }}</p>
            <ul class="badge-features">
              <li *ngFor="let feature of badge.features">
                <i class="fas fa-check"></i>
                {{ feature }}
              </li>
            </ul>
            <button class="select-btn" [class.selected]="selectedBadge === badge.id">
              {{ selectedBadge === badge.id ? 'Selected' : 'Select' }}
            </button>
          </div>
        </div>
      </section>

      <!-- Application Form -->
      <section class="application-section" *ngIf="selectedBadge">
        <div class="form-container">
          <div class="form-card">
            <h2>Business Information</h2>
            <p class="form-subtitle">Tell us about your company to complete verification</p>
            
            <div class="form-grid">
              <div class="input-group full">
                <label>Company Name *</label>
                <input 
                  type="text" 
                  [(ngModel)]="companyName"
                  placeholder="e.g., GraceKennedy Limited"
                  data-testid="company-name">
              </div>
              
              <div class="input-group">
                <label>Business Registration Number</label>
                <input 
                  type="text" 
                  [(ngModel)]="registrationNumber"
                  placeholder="e.g., 12345678"
                  data-testid="registration-number">
              </div>
              
              <div class="input-group">
                <label>Industry</label>
                <select [(ngModel)]="industry" data-testid="industry">
                  <option value="">Select industry</option>
                  <option value="retail">Retail</option>
                  <option value="finance">Finance & Banking</option>
                  <option value="technology">Technology</option>
                  <option value="healthcare">Healthcare</option>
                  <option value="hospitality">Hospitality & Tourism</option>
                  <option value="manufacturing">Manufacturing</option>
                  <option value="agriculture">Agriculture</option>
                  <option value="education">Education</option>
                  <option value="other">Other</option>
                </select>
              </div>
              
              <div class="input-group">
                <label>Company Website</label>
                <input 
                  type="url" 
                  [(ngModel)]="companyWebsite"
                  placeholder="https://yourcompany.com"
                  data-testid="company-website">
              </div>
              
              <div class="input-group">
                <label>Company Logo URL</label>
                <input 
                  type="url" 
                  [(ngModel)]="companyLogoUrl"
                  placeholder="https://yourcompany.com/logo.png"
                  data-testid="company-logo">
              </div>
              
              <div class="input-group full">
                <label>Contact Email *</label>
                <input 
                  type="email" 
                  [(ngModel)]="contactEmail"
                  placeholder="contact@company.com"
                  data-testid="contact-email">
              </div>
              
              <div class="input-group full">
                <label>Why do you want to be verified?</label>
                <textarea 
                  [(ngModel)]="reason"
                  rows="3"
                  placeholder="Tell us about your commitment to the Jamaica Care community..."
                  data-testid="reason"></textarea>
              </div>
            </div>

            <!-- Agreement -->
            <div class="agreement">
              <label class="checkbox-label">
                <input type="checkbox" [(ngModel)]="agreedToTerms">
                <span>I agree to the <a href="/terms" target="_blank">Terms of Service</a> and confirm that all information provided is accurate</span>
              </label>
            </div>

            <!-- Submit -->
            <button 
              class="submit-btn"
              [disabled]="isProcessing || !isFormValid()"
              (click)="submitApplication()"
              data-testid="submit-application">
              <span *ngIf="!isProcessing">
                <i class="fas fa-paper-plane"></i>
                Submit Application
              </span>
              <span *ngIf="isProcessing">
                <i class="fas fa-spinner fa-spin"></i>
                Submitting...
              </span>
            </button>
          </div>

          <!-- Info Sidebar -->
          <div class="info-sidebar">
            <div class="info-card">
              <h3>Verification Process</h3>
              <div class="process-steps">
                <div class="step">
                  <div class="step-number">1</div>
                  <div>
                    <strong>Submit Application</strong>
                    <p>Fill out your company details</p>
                  </div>
                </div>
                <div class="step">
                  <div class="step-number">2</div>
                  <div>
                    <strong>Review</strong>
                    <p>Our team verifies your business</p>
                  </div>
                </div>
                <div class="step">
                  <div class="step-number">3</div>
                  <div>
                    <strong>Get Verified</strong>
                    <p>Receive your badge in 2-3 days</p>
                  </div>
                </div>
              </div>
            </div>

            <div class="info-card">
              <h3>Why Get Verified?</h3>
              <ul class="why-list">
                <li><i class="fas fa-shield-alt"></i> Build trust with the community</li>
                <li><i class="fas fa-star"></i> Stand out from competitors</li>
                <li><i class="fas fa-users"></i> Attract quality volunteers</li>
                <li><i class="fas fa-chart-line"></i> Boost engagement by 40%</li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      <!-- Success Modal -->
      <div class="modal-overlay" *ngIf="showSuccess" (click)="closeSuccess()">
        <div class="success-modal" (click)="$event.stopPropagation()">
          <div class="success-icon">
            <i class="fas fa-hourglass-half"></i>
          </div>
          <h2>Application Submitted!</h2>
          <p>Your {{ getSelectedBadgeName() }} badge application is under review.</p>
          <div class="timeline">
            <p><i class="fas fa-clock"></i> Expected review time: <strong>2-3 business days</strong></p>
          </div>
          <p class="email-note">We'll send confirmation to <strong>{{ contactEmail }}</strong></p>
          <button class="close-btn" (click)="closeSuccess()">
            <i class="fas fa-thumbs-up"></i> Got it!
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .badge-page {
      min-height: 100vh;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }

    .hero {
      padding: 80px 24px 60px;
      text-align: center;
    }

    .hero-content {
      max-width: 600px;
      margin: 0 auto;
    }

    .verified-icon {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #10b981, #059669);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
    }

    .verified-icon i {
      font-size: 40px;
      color: #fff;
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

    .tiers-section {
      padding: 60px 24px;
      max-width: 1100px;
      margin: 0 auto;
    }

    .tiers-section h2 {
      color: #fff;
      font-size: 28px;
      text-align: center;
      margin: 0 0 40px;
    }

    .tiers-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 24px;
    }

    .tier-card {
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 24px;
      padding: 32px;
      text-align: center;
      cursor: pointer;
      transition: all 0.3s ease;
      position: relative;
    }

    .tier-card:hover {
      border-color: rgba(16, 185, 129, 0.5);
      transform: translateY(-4px);
    }

    .tier-card.selected {
      border-color: #10b981;
      background: rgba(16, 185, 129, 0.1);
    }

    .tier-card.featured {
      border-color: #f59e0b;
    }

    .featured-tag {
      position: absolute;
      top: -12px;
      left: 50%;
      transform: translateX(-50%);
      background: linear-gradient(135deg, #f59e0b, #f97316);
      color: #fff;
      padding: 6px 16px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
    }

    .badge-icon {
      width: 64px;
      height: 64px;
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 20px;
    }

    .badge-icon i {
      font-size: 28px;
      color: #fff;
    }

    .tier-card h3 {
      color: #fff;
      font-size: 24px;
      margin: 0 0 16px;
    }

    .badge-price {
      margin-bottom: 16px;
    }

    .badge-price .currency {
      color: rgba(255, 255, 255, 0.6);
      font-size: 18px;
      vertical-align: top;
    }

    .badge-price .amount {
      color: #fff;
      font-size: 42px;
      font-weight: 700;
    }

    .badge-price .period {
      color: rgba(255, 255, 255, 0.5);
      font-size: 14px;
    }

    .badge-desc {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
      margin: 0 0 20px;
    }

    .badge-features {
      list-style: none;
      padding: 0;
      margin: 0 0 24px;
      text-align: left;
    }

    .badge-features li {
      color: rgba(255, 255, 255, 0.8);
      padding: 8px 0;
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 14px;
    }

    .badge-features li i {
      color: #10b981;
    }

    .select-btn {
      width: 100%;
      padding: 14px;
      background: rgba(255, 255, 255, 0.1);
      border: none;
      border-radius: 10px;
      color: #fff;
      font-size: 15px;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .select-btn.selected {
      background: linear-gradient(135deg, #10b981, #059669);
    }

    .application-section {
      padding: 60px 24px;
      background: rgba(0, 0, 0, 0.2);
    }

    .form-container {
      max-width: 1100px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 1fr 350px;
      gap: 32px;
    }

    .form-card {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 24px;
      padding: 40px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .form-card h2 {
      color: #fff;
      font-size: 24px;
      margin: 0 0 8px;
    }

    .form-subtitle {
      color: rgba(255, 255, 255, 0.6);
      margin: 0 0 32px;
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 24px;
    }

    .input-group.full {
      grid-column: span 2;
    }

    .input-group label {
      display: block;
      color: rgba(255, 255, 255, 0.7);
      font-size: 14px;
      margin-bottom: 8px;
    }

    .input-group input,
    .input-group select,
    .input-group textarea {
      width: 100%;
      padding: 14px 16px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 10px;
      color: #fff;
      font-size: 15px;
    }

    .input-group select {
      cursor: pointer;
    }

    .input-group select option {
      background: #1e293b;
    }

    .input-group textarea {
      resize: vertical;
      font-family: inherit;
    }

    .input-group input:focus,
    .input-group select:focus,
    .input-group textarea:focus {
      outline: none;
      border-color: #10b981;
    }

    .agreement {
      margin-bottom: 24px;
    }

    .checkbox-label {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      color: rgba(255, 255, 255, 0.7);
      font-size: 14px;
      cursor: pointer;
    }

    .checkbox-label input {
      margin-top: 3px;
    }

    .checkbox-label a {
      color: #60a5fa;
    }

    .submit-btn {
      width: 100%;
      padding: 18px;
      background: linear-gradient(135deg, #10b981, #059669);
      border: none;
      border-radius: 12px;
      color: #fff;
      font-size: 18px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      transition: all 0.3s ease;
    }

    .submit-btn:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 10px 30px rgba(16, 185, 129, 0.3);
    }

    .submit-btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .info-sidebar {
      display: flex;
      flex-direction: column;
      gap: 24px;
    }

    .info-card {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 20px;
      padding: 28px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .info-card h3 {
      color: #fff;
      font-size: 18px;
      margin: 0 0 20px;
    }

    .process-steps {
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .step {
      display: flex;
      gap: 16px;
    }

    .step-number {
      width: 32px;
      height: 32px;
      background: linear-gradient(135deg, #10b981, #059669);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      font-weight: 600;
      flex-shrink: 0;
    }

    .step strong {
      color: #fff;
      display: block;
      margin-bottom: 2px;
    }

    .step p {
      color: rgba(255, 255, 255, 0.6);
      font-size: 13px;
      margin: 0;
    }

    .why-list {
      list-style: none;
      padding: 0;
      margin: 0;
    }

    .why-list li {
      color: rgba(255, 255, 255, 0.8);
      padding: 10px 0;
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 14px;
    }

    .why-list li i {
      color: #10b981;
      width: 20px;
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
      max-width: 420px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .success-icon {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #f59e0b, #f97316);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
    }

    .success-icon i {
      font-size: 36px;
      color: #fff;
    }

    .success-modal h2 {
      color: #fff;
      font-size: 28px;
      margin: 0 0 16px;
    }

    .success-modal > p {
      color: rgba(255, 255, 255, 0.7);
      margin: 0 0 16px;
    }

    .timeline {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 10px;
      padding: 16px;
      margin-bottom: 16px;
    }

    .timeline p {
      color: rgba(255, 255, 255, 0.8);
      margin: 0;
    }

    .timeline i {
      color: #f59e0b;
      margin-right: 8px;
    }

    .email-note {
      font-size: 14px;
    }

    .close-btn {
      margin-top: 16px;
      padding: 14px 32px;
      background: linear-gradient(135deg, #10b981, #059669);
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
      .tiers-grid {
        grid-template-columns: 1fr;
      }

      .form-container {
        grid-template-columns: 1fr;
      }

      .form-grid {
        grid-template-columns: 1fr;
      }

      .input-group.full {
        grid-column: span 1;
      }
    }
  `]
})
export class BusinessBadgeComponent implements OnInit {
  badgeTiers = [
    {
      id: 'standard',
      name: 'Standard',
      price: 99,
      gradient: 'linear-gradient(135deg, #6b7280, #4b5563)',
      description: 'Perfect for small businesses',
      featured: false,
      features: [
        'Verified badge on profile',
        'Priority search listing',
        'Trust indicator',
        'Basic analytics'
      ]
    },
    {
      id: 'gold',
      name: 'Gold',
      price: 249,
      gradient: 'linear-gradient(135deg, #f59e0b, #d97706)',
      description: 'For growing companies',
      featured: true,
      features: [
        'Everything in Standard',
        'Featured in directory',
        'Monthly impact reports',
        'Priority support',
        'Custom badge colors'
      ]
    },
    {
      id: 'platinum',
      name: 'Platinum',
      price: 499,
      gradient: 'linear-gradient(135deg, #8b5cf6, #7c3aed)',
      description: 'Enterprise solution',
      featured: false,
      features: [
        'Everything in Gold',
        'Homepage spotlight',
        'Dedicated account manager',
        'API access',
        'Custom integrations',
        'Unlimited team members'
      ]
    }
  ];

  selectedBadge: string | null = null;
  
  companyName = '';
  registrationNumber = '';
  industry = '';
  companyWebsite = '';
  companyLogoUrl = '';
  contactEmail = '';
  reason = '';
  agreedToTerms = false;
  
  isProcessing = false;
  showSuccess = false;

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {}

  getSelectedBadgeName(): string {
    const badge = this.badgeTiers.find(b => b.id === this.selectedBadge);
    return badge ? badge.name : '';
  }

  isFormValid(): boolean {
    return !!(this.selectedBadge && this.companyName && this.contactEmail.includes('@') && this.agreedToTerms);
  }

  submitApplication() {
    if (!this.isFormValid()) return;

    const token = localStorage.getItem('token');
    if (!token) {
      this.router.navigate(['/login']);
      return;
    }

    this.isProcessing = true;

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    const body = {
      company_name: this.companyName,
      company_website: this.companyWebsite || null,
      company_logo_url: this.companyLogoUrl || null
    };

    this.http.post<any>(`${environment.apiUrl}/premium/business-badge/apply`, body, { headers }).subscribe({
      next: () => {
        this.isProcessing = false;
        this.showSuccess = true;
      },
      error: () => {
        this.isProcessing = false;
        alert('Failed to submit application. Please try again.');
      }
    });
  }

  closeSuccess() {
    this.showSuccess = false;
    this.router.navigate(['/']);
  }
}
