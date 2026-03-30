import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-sponsor-parish',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="sponsor-page" data-testid="sponsor-parish-page">
      <!-- Hero -->
      <section class="hero">
        <div class="hero-content">
          <div class="hero-badge">
            <i class="fas fa-building"></i>
            Corporate Sponsorship
          </div>
          <h1>Sponsor a Parish</h1>
          <p>Make a lasting impact in a specific community. Your company will be featured on the parish page and recognized across our platform.</p>
        </div>
      </section>

      <!-- Parish Selection Grid -->
      <section class="parish-section">
        <h2>Choose a Parish to Sponsor</h2>
        <div class="parish-grid">
          <div 
            *ngFor="let parish of parishes"
            class="parish-card"
            [class.selected]="selectedParish === parish.name"
            [class.sponsored]="parish.isSponsored"
            (click)="!parish.isSponsored && selectParish(parish.name)"
            [attr.data-testid]="'parish-' + parish.name">
            <div class="parish-icon">
              <i class="fas fa-map-marker-alt"></i>
            </div>
            <h3>{{ parish.name }}</h3>
            <div class="parish-stats">
              <span><i class="fas fa-users"></i> {{ parish.volunteers }} volunteers</span>
              <span><i class="fas fa-hand-holding-heart"></i> {{ parish.requests }} requests</span>
            </div>
            <div class="sponsored-badge" *ngIf="parish.isSponsored">
              <i class="fas fa-check-circle"></i> Sponsored
            </div>
            <div class="select-indicator" *ngIf="selectedParish === parish.name && !parish.isSponsored">
              <i class="fas fa-check"></i>
            </div>
          </div>
        </div>
      </section>

      <!-- Sponsorship Tiers -->
      <section class="tiers-section" *ngIf="selectedParish">
        <h2>Select Sponsorship Level for {{ selectedParish }}</h2>
        <div class="tiers-grid">
          <div 
            *ngFor="let tier of tiers"
            class="tier-card"
            [class.selected]="selectedTier === tier.id"
            [class.popular]="tier.popular"
            (click)="selectedTier = tier.id"
            [attr.data-testid]="'tier-' + tier.id">
            <div class="popular-badge" *ngIf="tier.popular">Most Popular</div>
            <div class="tier-header">
              <h3>{{ tier.name }}</h3>
              <div class="tier-price">
                <span class="currency">$</span>
                <span class="amount">{{ tier.price }}</span>
                <span class="period">/{{ tier.duration }} months</span>
              </div>
            </div>
            <ul class="tier-features">
              <li *ngFor="let feature of tier.features">
                <i class="fas fa-check"></i>
                {{ feature }}
              </li>
            </ul>
            <button class="select-tier-btn" [class.selected]="selectedTier === tier.id">
              {{ selectedTier === tier.id ? 'Selected' : 'Select' }}
            </button>
          </div>
        </div>
      </section>

      <!-- Company Info Form -->
      <section class="company-section" *ngIf="selectedTier">
        <div class="company-form-card">
          <h2>Company Information</h2>
          <div class="form-grid">
            <div class="input-group full">
              <label>Company Name *</label>
              <input 
                type="text" 
                [(ngModel)]="companyName" 
                placeholder="e.g., Digicel Jamaica"
                data-testid="company-name">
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
                placeholder="partnerships@company.com"
                data-testid="contact-email">
            </div>
          </div>

          <!-- Summary -->
          <div class="sponsorship-summary">
            <div class="summary-item">
              <span>Parish</span>
              <strong>{{ selectedParish }}</strong>
            </div>
            <div class="summary-item">
              <span>Sponsorship Level</span>
              <strong>{{ getSelectedTierName() }}</strong>
            </div>
            <div class="summary-item">
              <span>Duration</span>
              <strong>{{ getSelectedTierDuration() }} months</strong>
            </div>
            <div class="summary-item total">
              <span>Total Investment</span>
              <strong class="price">\${{ getSelectedTierPrice() }}</strong>
            </div>
          </div>

          <button 
            class="submit-btn"
            [disabled]="isProcessing || !isFormValid()"
            (click)="submitSponsorship()"
            data-testid="submit-sponsorship">
            <span *ngIf="!isProcessing">
              <i class="fas fa-handshake"></i>
              Become a Sponsor
            </span>
            <span *ngIf="isProcessing">
              <i class="fas fa-spinner fa-spin"></i>
              Processing...
            </span>
          </button>
        </div>

        <!-- Benefits Sidebar -->
        <div class="benefits-sidebar">
          <h3>Sponsorship Benefits</h3>
          <div class="benefit-item">
            <div class="benefit-icon"><i class="fas fa-eye"></i></div>
            <div>
              <strong>Brand Visibility</strong>
              <p>Your logo displayed prominently on the parish page</p>
            </div>
          </div>
          <div class="benefit-item">
            <div class="benefit-icon"><i class="fas fa-chart-line"></i></div>
            <div>
              <strong>Impact Reports</strong>
              <p>Monthly reports showing your contribution's impact</p>
            </div>
          </div>
          <div class="benefit-item">
            <div class="benefit-icon"><i class="fas fa-newspaper"></i></div>
            <div>
              <strong>Newsletter Feature</strong>
              <p>Recognition in our community newsletter</p>
            </div>
          </div>
          <div class="benefit-item">
            <div class="benefit-icon"><i class="fas fa-receipt"></i></div>
            <div>
              <strong>Tax Deductible</strong>
              <p>Full documentation for tax benefits</p>
            </div>
          </div>
        </div>
      </section>

      <!-- Success Modal -->
      <div class="modal-overlay" *ngIf="showSuccess" (click)="closeSuccess()">
        <div class="success-modal" (click)="$event.stopPropagation()">
          <div class="success-icon">
            <i class="fas fa-trophy"></i>
          </div>
          <h2>Welcome, Sponsor!</h2>
          <p>Thank you for sponsoring <strong>{{ selectedParish }}</strong>!</p>
          <p>Our team will contact you within 24 hours to finalize the partnership.</p>
          <div class="next-steps">
            <h4>What's Next?</h4>
            <ul>
              <li><i class="fas fa-check"></i> Partnership agreement via email</li>
              <li><i class="fas fa-check"></i> Logo setup on parish page</li>
              <li><i class="fas fa-check"></i> Welcome kit & media assets</li>
            </ul>
          </div>
          <button class="close-btn" (click)="closeSuccess()">
            <i class="fas fa-home"></i> Return Home
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .sponsor-page {
      min-height: 100vh;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }

    .hero {
      padding: 80px 24px 60px;
      text-align: center;
      background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(147, 51, 234, 0.1) 100%);
    }

    .hero-content {
      max-width: 700px;
      margin: 0 auto;
    }

    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(59, 130, 246, 0.2);
      color: #60a5fa;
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

    .parish-section {
      padding: 60px 24px;
      max-width: 1200px;
      margin: 0 auto;
    }

    .parish-section h2 {
      color: #fff;
      font-size: 28px;
      text-align: center;
      margin: 0 0 40px;
    }

    .parish-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 20px;
    }

    .parish-card {
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 16px;
      padding: 24px;
      text-align: center;
      cursor: pointer;
      transition: all 0.3s ease;
      position: relative;
    }

    .parish-card:hover:not(.sponsored) {
      border-color: rgba(59, 130, 246, 0.5);
      transform: translateY(-4px);
    }

    .parish-card.selected {
      border-color: #3b82f6;
      background: rgba(59, 130, 246, 0.1);
    }

    .parish-card.sponsored {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .parish-icon {
      width: 48px;
      height: 48px;
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 16px;
    }

    .parish-icon i {
      color: #fff;
      font-size: 20px;
    }

    .parish-card h3 {
      color: #fff;
      font-size: 16px;
      margin: 0 0 12px;
    }

    .parish-stats {
      display: flex;
      flex-direction: column;
      gap: 6px;
      font-size: 12px;
      color: rgba(255, 255, 255, 0.5);
    }

    .parish-stats i {
      margin-right: 6px;
    }

    .sponsored-badge {
      position: absolute;
      top: 12px;
      right: 12px;
      background: rgba(16, 185, 129, 0.2);
      color: #10b981;
      padding: 4px 10px;
      border-radius: 20px;
      font-size: 11px;
    }

    .select-indicator {
      position: absolute;
      top: 12px;
      right: 12px;
      width: 28px;
      height: 28px;
      background: #3b82f6;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
    }

    .tiers-section {
      padding: 60px 24px;
      background: rgba(0, 0, 0, 0.2);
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
      max-width: 1000px;
      margin: 0 auto;
    }

    .tier-card {
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 20px;
      padding: 32px;
      position: relative;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .tier-card:hover {
      border-color: rgba(59, 130, 246, 0.5);
    }

    .tier-card.selected {
      border-color: #3b82f6;
      background: rgba(59, 130, 246, 0.1);
    }

    .tier-card.popular {
      border-color: #f59e0b;
    }

    .popular-badge {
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

    .tier-header h3 {
      color: #fff;
      font-size: 22px;
      margin: 0 0 16px;
    }

    .tier-price {
      margin-bottom: 24px;
    }

    .tier-price .currency {
      color: rgba(255, 255, 255, 0.6);
      font-size: 18px;
      vertical-align: top;
    }

    .tier-price .amount {
      color: #fff;
      font-size: 42px;
      font-weight: 700;
    }

    .tier-price .period {
      color: rgba(255, 255, 255, 0.5);
      font-size: 14px;
    }

    .tier-features {
      list-style: none;
      padding: 0;
      margin: 0 0 24px;
    }

    .tier-features li {
      color: rgba(255, 255, 255, 0.8);
      padding: 10px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .tier-features li i {
      color: #10b981;
    }

    .select-tier-btn {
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

    .select-tier-btn.selected {
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
    }

    .company-section {
      padding: 60px 24px;
      max-width: 1100px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 1fr 350px;
      gap: 32px;
    }

    .company-form-card {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 24px;
      padding: 40px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .company-form-card h2 {
      color: #fff;
      font-size: 24px;
      margin: 0 0 32px;
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 32px;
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

    .input-group input {
      width: 100%;
      padding: 14px 16px;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 10px;
      color: #fff;
      font-size: 15px;
    }

    .input-group input:focus {
      outline: none;
      border-color: #3b82f6;
    }

    .sponsorship-summary {
      background: rgba(0, 0, 0, 0.2);
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 24px;
    }

    .summary-item {
      display: flex;
      justify-content: space-between;
      padding: 10px 0;
      color: rgba(255, 255, 255, 0.7);
    }

    .summary-item strong {
      color: #fff;
    }

    .summary-item.total {
      border-top: 1px solid rgba(255, 255, 255, 0.1);
      margin-top: 12px;
      padding-top: 16px;
    }

    .summary-item .price {
      color: #3b82f6;
      font-size: 24px;
    }

    .submit-btn {
      width: 100%;
      padding: 18px;
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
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
      box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3);
    }

    .submit-btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .benefits-sidebar {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 24px;
      padding: 32px;
      border: 1px solid rgba(255, 255, 255, 0.1);
      height: fit-content;
    }

    .benefits-sidebar h3 {
      color: #fff;
      font-size: 20px;
      margin: 0 0 24px;
    }

    .benefit-item {
      display: flex;
      gap: 16px;
      margin-bottom: 24px;
    }

    .benefit-icon {
      width: 44px;
      height: 44px;
      background: rgba(59, 130, 246, 0.2);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .benefit-icon i {
      color: #60a5fa;
      font-size: 18px;
    }

    .benefit-item strong {
      color: #fff;
      display: block;
      margin-bottom: 4px;
    }

    .benefit-item p {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
      margin: 0;
      line-height: 1.4;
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
      background: linear-gradient(135deg, #f59e0b, #f97316);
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
      margin: 0 0 8px;
    }

    .next-steps {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 12px;
      padding: 20px;
      margin: 24px 0;
      text-align: left;
    }

    .next-steps h4 {
      color: #fff;
      margin: 0 0 12px;
      font-size: 14px;
    }

    .next-steps ul {
      list-style: none;
      padding: 0;
      margin: 0;
    }

    .next-steps li {
      color: rgba(255, 255, 255, 0.7);
      padding: 6px 0;
      font-size: 14px;
    }

    .next-steps li i {
      color: #10b981;
      margin-right: 8px;
    }

    .close-btn {
      padding: 14px 32px;
      background: linear-gradient(135deg, #3b82f6, #2563eb);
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

      .company-section {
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
export class SponsorParishComponent implements OnInit {
  parishes = [
    { name: 'Kingston', volunteers: 45, requests: 120, isSponsored: false },
    { name: 'St. Andrew', volunteers: 38, requests: 95, isSponsored: true },
    { name: 'St. Thomas', volunteers: 22, requests: 48, isSponsored: false },
    { name: 'Portland', volunteers: 18, requests: 35, isSponsored: false },
    { name: 'St. Mary', volunteers: 25, requests: 52, isSponsored: false },
    { name: 'St. Ann', volunteers: 32, requests: 78, isSponsored: false },
    { name: 'Trelawny', volunteers: 15, requests: 28, isSponsored: false },
    { name: 'St. James', volunteers: 42, requests: 110, isSponsored: true },
    { name: 'Hanover', volunteers: 12, requests: 22, isSponsored: false },
    { name: 'Westmoreland', volunteers: 20, requests: 45, isSponsored: false },
    { name: 'St. Elizabeth', volunteers: 28, requests: 62, isSponsored: false },
    { name: 'Manchester', volunteers: 30, requests: 70, isSponsored: false },
    { name: 'Clarendon', volunteers: 24, requests: 55, isSponsored: false },
    { name: 'St. Catherine', volunteers: 48, requests: 130, isSponsored: false }
  ];

  tiers = [
    {
      id: 'bronze',
      name: 'Bronze',
      price: 500,
      duration: 3,
      popular: false,
      features: [
        'Logo on parish page',
        'Monthly impact report',
        'Social media mention',
        'Certificate of partnership'
      ]
    },
    {
      id: 'silver',
      name: 'Silver',
      price: 900,
      duration: 6,
      popular: true,
      features: [
        'Everything in Bronze',
        'Featured in newsletter',
        'Quarterly impact video',
        'Press release mention',
        'Event naming rights'
      ]
    },
    {
      id: 'gold',
      name: 'Gold',
      price: 1500,
      duration: 12,
      popular: false,
      features: [
        'Everything in Silver',
        'Homepage feature',
        'Annual CSR report',
        'VIP volunteer events',
        'Custom impact campaign',
        'Executive meet & greet'
      ]
    }
  ];

  selectedParish: string | null = null;
  selectedTier: string | null = null;
  
  companyName = '';
  companyWebsite = '';
  companyLogoUrl = '';
  contactEmail = '';
  
  isProcessing = false;
  showSuccess = false;

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {}

  selectParish(name: string) {
    this.selectedParish = name;
    this.selectedTier = null;
  }

  getSelectedTierName(): string {
    const tier = this.tiers.find(t => t.id === this.selectedTier);
    return tier ? tier.name : '';
  }

  getSelectedTierPrice(): number {
    const tier = this.tiers.find(t => t.id === this.selectedTier);
    return tier ? tier.price : 0;
  }

  getSelectedTierDuration(): number {
    const tier = this.tiers.find(t => t.id === this.selectedTier);
    return tier ? tier.duration : 0;
  }

  isFormValid(): boolean {
    return !!(this.selectedParish && this.selectedTier && this.companyName && this.contactEmail.includes('@'));
  }

  submitSponsorship() {
    if (!this.isFormValid()) return;

    const token = localStorage.getItem('token');
    if (!token) {
      this.router.navigate(['/login']);
      return;
    }

    this.isProcessing = true;

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    const tier = this.tiers.find(t => t.id === this.selectedTier);
    
    const body = {
      parish: this.selectedParish,
      amount: tier?.price || 0,
      company_name: this.companyName,
      company_logo_url: this.companyLogoUrl || null,
      duration_months: tier?.duration || 3
    };

    this.http.post<any>(`${environment.apiUrl}/premium/sponsor-parish`, body, { headers }).subscribe({
      next: () => {
        this.isProcessing = false;
        this.showSuccess = true;
      },
      error: () => {
        this.isProcessing = false;
        alert('Failed to submit sponsorship. Please try again.');
      }
    });
  }

  closeSuccess() {
    this.showSuccess = false;
    this.router.navigate(['/']);
  }
}
