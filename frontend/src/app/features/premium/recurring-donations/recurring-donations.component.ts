import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-recurring-donations',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="recurring-page" data-testid="recurring-donations-page">
      <!-- Hero Section -->
      <section class="hero">
        <div class="hero-content">
          <div class="hero-badge">
            <i class="fas fa-heart"></i>
            Monthly Giving
          </div>
          <h1>Become a Sustaining Supporter</h1>
          <p>Your recurring donation provides stable, predictable support that helps us plan for the future and serve more Jamaicans in need.</p>
        </div>
      </section>

      <!-- Impact Stats -->
      <section class="impact-stats">
        <div class="stat-card">
          <i class="fas fa-users"></i>
          <div class="stat-number">500+</div>
          <div class="stat-label">People Helped Monthly</div>
        </div>
        <div class="stat-card">
          <i class="fas fa-hand-holding-heart"></i>
          <div class="stat-number">200+</div>
          <div class="stat-label">Active Volunteers</div>
        </div>
        <div class="stat-card">
          <i class="fas fa-map-marker-alt"></i>
          <div class="stat-number">14</div>
          <div class="stat-label">Parishes Served</div>
        </div>
      </section>

      <!-- Donation Form -->
      <section class="donation-section">
        <div class="donation-card">
          <h2>Set Up Your Recurring Gift</h2>
          
          <!-- Frequency Selection -->
          <div class="frequency-selector">
            <button 
              *ngFor="let freq of frequencies"
              [class.active]="selectedFrequency === freq.value"
              (click)="selectedFrequency = freq.value"
              [attr.data-testid]="'freq-' + freq.value">
              {{ freq.label }}
            </button>
          </div>

          <!-- Amount Selection -->
          <div class="amount-section">
            <h3>Select Amount</h3>
            <div class="amount-grid">
              <button 
                *ngFor="let amt of amounts"
                [class.active]="selectedAmount === amt"
                (click)="selectAmount(amt)"
                [attr.data-testid]="'amount-' + amt">
                <span class="currency">$</span>{{ amt }}
              </button>
              <div class="custom-amount" [class.active]="isCustomAmount">
                <span class="currency">$</span>
                <input 
                  type="number" 
                  [(ngModel)]="customAmount"
                  (focus)="isCustomAmount = true"
                  placeholder="Other"
                  min="1"
                  data-testid="custom-amount">
              </div>
            </div>
          </div>

          <!-- Donor Info -->
          <div class="donor-info">
            <div class="input-group">
              <label>Your Name</label>
              <input type="text" [(ngModel)]="donorName" placeholder="John Smith" data-testid="donor-name">
            </div>
            <div class="input-group">
              <label>Email Address</label>
              <input type="email" [(ngModel)]="donorEmail" placeholder="john@example.com" data-testid="donor-email">
            </div>
          </div>

          <!-- Summary -->
          <div class="donation-summary">
            <div class="summary-row">
              <span>{{ getFrequencyLabel() }} Donation</span>
              <span class="amount">\${{ getSelectedAmount() }}</span>
            </div>
            <div class="summary-row total">
              <span>Annual Impact</span>
              <span class="amount">\${{ getAnnualAmount() }}</span>
            </div>
          </div>

          <!-- Submit Button -->
          <button 
            class="donate-btn"
            [disabled]="isProcessing || !isFormValid()"
            (click)="submitDonation()"
            data-testid="submit-donation">
            <span *ngIf="!isProcessing">
              <i class="fas fa-heart"></i>
              Start {{ getFrequencyLabel() }} Giving
            </span>
            <span *ngIf="isProcessing">
              <i class="fas fa-spinner fa-spin"></i>
              Processing...
            </span>
          </button>

          <p class="secure-note">
            <i class="fas fa-lock"></i>
            Secure payment powered by PayPal. Cancel anytime.
          </p>
        </div>

        <!-- Benefits Sidebar -->
        <div class="benefits-card">
          <h3>Why Give Monthly?</h3>
          <ul class="benefits-list">
            <li>
              <i class="fas fa-check-circle"></i>
              <div>
                <strong>Reliable Support</strong>
                <p>Your consistent giving helps us plan and serve more effectively</p>
              </div>
            </li>
            <li>
              <i class="fas fa-check-circle"></i>
              <div>
                <strong>Greater Impact</strong>
                <p>Monthly donors contribute 4x more annually than one-time givers</p>
              </div>
            </li>
            <li>
              <i class="fas fa-check-circle"></i>
              <div>
                <strong>Exclusive Updates</strong>
                <p>Receive monthly impact reports and stories from the field</p>
              </div>
            </li>
            <li>
              <i class="fas fa-check-circle"></i>
              <div>
                <strong>Tax Benefits</strong>
                <p>Annual giving statement for tax deduction purposes</p>
              </div>
            </li>
            <li>
              <i class="fas fa-check-circle"></i>
              <div>
                <strong>Sustainer Badge</strong>
                <p>Special recognition on your profile and leaderboard</p>
              </div>
            </li>
          </ul>
        </div>
      </section>

      <!-- Success Modal -->
      <div class="modal-overlay" *ngIf="showSuccess" (click)="showSuccess = false">
        <div class="success-modal" (click)="$event.stopPropagation()">
          <div class="success-icon">
            <i class="fas fa-check-circle"></i>
          </div>
          <h2>Thank You!</h2>
          <p>Your {{ getFrequencyLabel().toLowerCase() }} donation of <strong>\${{ getSelectedAmount() }}</strong> has been set up successfully.</p>
          <p class="next-billing">Next billing date: <strong>{{ nextBillingDate }}</strong></p>
          <button class="close-btn" (click)="showSuccess = false">
            <i class="fas fa-home"></i> Return Home
          </button>
        </div>
      </div>

      <!-- Error Message -->
      <div class="error-toast" *ngIf="errorMessage">
        <i class="fas fa-exclamation-circle"></i>
        {{ errorMessage }}
        <button (click)="errorMessage = ''"><i class="fas fa-times"></i></button>
      </div>
    </div>
  `,
  styles: [`
    .recurring-page {
      min-height: 100vh;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    }

    .hero {
      padding: 80px 24px 60px;
      text-align: center;
      background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(249, 115, 22, 0.1) 100%);
    }

    .hero-content {
      max-width: 700px;
      margin: 0 auto;
    }

    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(239, 68, 68, 0.2);
      color: #f87171;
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
      line-height: 1.2;
    }

    .hero p {
      color: rgba(255, 255, 255, 0.7);
      font-size: 18px;
      line-height: 1.6;
      margin: 0;
    }

    .impact-stats {
      display: flex;
      justify-content: center;
      gap: 40px;
      padding: 40px 24px;
      flex-wrap: wrap;
    }

    .stat-card {
      text-align: center;
      padding: 24px;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 16px;
      min-width: 150px;
    }

    .stat-card i {
      font-size: 32px;
      color: #f87171;
      margin-bottom: 12px;
    }

    .stat-number {
      font-size: 36px;
      font-weight: 700;
      color: #fff;
    }

    .stat-label {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
      margin-top: 4px;
    }

    .donation-section {
      display: grid;
      grid-template-columns: 1fr 380px;
      gap: 32px;
      max-width: 1100px;
      margin: 0 auto;
      padding: 0 24px 80px;
    }

    .donation-card {
      background: rgba(255, 255, 255, 0.05);
      backdrop-filter: blur(10px);
      border-radius: 24px;
      padding: 40px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .donation-card h2 {
      color: #fff;
      font-size: 24px;
      margin: 0 0 24px;
    }

    .frequency-selector {
      display: flex;
      gap: 12px;
      margin-bottom: 32px;
    }

    .frequency-selector button {
      flex: 1;
      padding: 14px 20px;
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 12px;
      color: rgba(255, 255, 255, 0.7);
      font-size: 15px;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .frequency-selector button:hover {
      border-color: rgba(239, 68, 68, 0.5);
    }

    .frequency-selector button.active {
      background: linear-gradient(135deg, #ef4444, #f97316);
      border-color: transparent;
      color: #fff;
    }

    .amount-section h3 {
      color: rgba(255, 255, 255, 0.8);
      font-size: 14px;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin: 0 0 16px;
    }

    .amount-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-bottom: 32px;
    }

    .amount-grid button {
      padding: 16px;
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 12px;
      color: #fff;
      font-size: 20px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .amount-grid button .currency {
      font-size: 14px;
      opacity: 0.7;
    }

    .amount-grid button:hover {
      border-color: rgba(239, 68, 68, 0.5);
      transform: translateY(-2px);
    }

    .amount-grid button.active {
      background: linear-gradient(135deg, #ef4444, #f97316);
      border-color: transparent;
    }

    .custom-amount {
      display: flex;
      align-items: center;
      padding: 8px 16px;
      background: rgba(255, 255, 255, 0.05);
      border: 2px solid rgba(255, 255, 255, 0.1);
      border-radius: 12px;
      transition: all 0.3s ease;
    }

    .custom-amount.active {
      border-color: #ef4444;
    }

    .custom-amount .currency {
      color: rgba(255, 255, 255, 0.5);
      font-size: 16px;
      margin-right: 4px;
    }

    .custom-amount input {
      background: transparent;
      border: none;
      color: #fff;
      font-size: 18px;
      width: 100%;
      outline: none;
    }

    .custom-amount input::placeholder {
      color: rgba(255, 255, 255, 0.4);
    }

    .donor-info {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      margin-bottom: 32px;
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
      transition: border-color 0.3s;
    }

    .input-group input:focus {
      outline: none;
      border-color: #ef4444;
    }

    .donation-summary {
      background: rgba(0, 0, 0, 0.2);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }

    .summary-row {
      display: flex;
      justify-content: space-between;
      color: rgba(255, 255, 255, 0.7);
      padding: 8px 0;
    }

    .summary-row.total {
      border-top: 1px solid rgba(255, 255, 255, 0.1);
      margin-top: 8px;
      padding-top: 16px;
      color: #fff;
      font-weight: 600;
    }

    .summary-row .amount {
      font-weight: 600;
      color: #f87171;
    }

    .donate-btn {
      width: 100%;
      padding: 18px;
      background: linear-gradient(135deg, #ef4444, #f97316);
      border: none;
      border-radius: 12px;
      color: #fff;
      font-size: 18px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s ease;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
    }

    .donate-btn:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 10px 30px rgba(239, 68, 68, 0.3);
    }

    .donate-btn:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }

    .secure-note {
      text-align: center;
      color: rgba(255, 255, 255, 0.5);
      font-size: 13px;
      margin-top: 16px;
    }

    .secure-note i {
      margin-right: 6px;
    }

    .benefits-card {
      background: rgba(255, 255, 255, 0.05);
      backdrop-filter: blur(10px);
      border-radius: 24px;
      padding: 32px;
      border: 1px solid rgba(255, 255, 255, 0.1);
      height: fit-content;
    }

    .benefits-card h3 {
      color: #fff;
      font-size: 20px;
      margin: 0 0 24px;
    }

    .benefits-list {
      list-style: none;
      padding: 0;
      margin: 0;
    }

    .benefits-list li {
      display: flex;
      gap: 16px;
      margin-bottom: 20px;
    }

    .benefits-list li i {
      color: #10b981;
      font-size: 20px;
      margin-top: 2px;
    }

    .benefits-list li strong {
      color: #fff;
      display: block;
      margin-bottom: 4px;
    }

    .benefits-list li p {
      color: rgba(255, 255, 255, 0.6);
      font-size: 14px;
      margin: 0;
      line-height: 1.5;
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
      max-width: 400px;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .success-icon {
      width: 80px;
      height: 80px;
      background: linear-gradient(135deg, #10b981, #059669);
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

    .success-modal p {
      color: rgba(255, 255, 255, 0.7);
      margin: 0 0 12px;
    }

    .next-billing {
      color: #10b981 !important;
    }

    .close-btn {
      margin-top: 24px;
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

    .error-toast {
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      background: #ef4444;
      color: #fff;
      padding: 16px 24px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      gap: 12px;
      z-index: 1000;
    }

    .error-toast button {
      background: transparent;
      border: none;
      color: #fff;
      cursor: pointer;
      padding: 4px;
    }

    @media (max-width: 900px) {
      .donation-section {
        grid-template-columns: 1fr;
      }

      .amount-grid {
        grid-template-columns: repeat(2, 1fr);
      }

      .donor-info {
        grid-template-columns: 1fr;
      }

      .hero h1 {
        font-size: 32px;
      }
    }
  `]
})
export class RecurringDonationsComponent implements OnInit {
  frequencies = [
    { label: 'Monthly', value: 'monthly' },
    { label: 'Quarterly', value: 'quarterly' },
    { label: 'Yearly', value: 'yearly' }
  ];
  
  amounts = [10, 25, 50, 100, 250, 500];
  
  selectedFrequency = 'monthly';
  selectedAmount: number | null = 25;
  customAmount: number | null = null;
  isCustomAmount = false;
  
  donorName = '';
  donorEmail = '';
  
  isProcessing = false;
  showSuccess = false;
  errorMessage = '';
  nextBillingDate = '';

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {
    // Pre-fill from user data if logged in
    const userData = localStorage.getItem('user');
    if (userData) {
      const user = JSON.parse(userData);
      this.donorName = user.name || '';
      this.donorEmail = user.email || '';
    }
  }

  selectAmount(amount: number) {
    this.selectedAmount = amount;
    this.isCustomAmount = false;
    this.customAmount = null;
  }

  getSelectedAmount(): number {
    return this.isCustomAmount && this.customAmount ? this.customAmount : (this.selectedAmount || 0);
  }

  getFrequencyLabel(): string {
    const freq = this.frequencies.find(f => f.value === this.selectedFrequency);
    return freq ? freq.label : 'Monthly';
  }

  getAnnualAmount(): number {
    const amount = this.getSelectedAmount();
    switch (this.selectedFrequency) {
      case 'monthly': return amount * 12;
      case 'quarterly': return amount * 4;
      case 'yearly': return amount;
      default: return amount * 12;
    }
  }

  isFormValid(): boolean {
    return this.getSelectedAmount() > 0 && this.donorEmail.includes('@');
  }

  submitDonation() {
    if (!this.isFormValid()) return;

    const token = localStorage.getItem('token');
    if (!token) {
      this.router.navigate(['/login']);
      return;
    }

    this.isProcessing = true;
    this.errorMessage = '';

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    const body = {
      amount: this.getSelectedAmount(),
      frequency: this.selectedFrequency,
      donor_name: this.donorName,
      donor_email: this.donorEmail
    };

    this.http.post<any>(`${environment.apiUrl}/premium/recurring-donation`, body, { headers }).subscribe({
      next: (response) => {
        this.isProcessing = false;
        this.showSuccess = true;
        this.nextBillingDate = response.next_billing_date || 'Next month';
      },
      error: (error) => {
        this.isProcessing = false;
        this.errorMessage = error.error?.detail || 'Failed to set up recurring donation. Please try again.';
      }
    });
  }
}
