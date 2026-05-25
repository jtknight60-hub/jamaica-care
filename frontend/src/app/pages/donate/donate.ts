import { Component, inject, OnInit, AfterViewInit, PLATFORM_ID, Inject } from '@angular/core';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { DonationAssistantComponent } from '../../shared/components/donation-assistant/donation-assistant.component';
import { environment } from '../../environments/environment';
import { TranslationService } from '../../services/translation.service';

declare var Square: any;

@Component({
  selector: 'app-donate',
  standalone: true,
  imports: [CommonModule, FormsModule, DonationAssistantComponent],
  templateUrl: './donate.html',
  styleUrl: './donate.css'
})
export class DonateComponent implements OnInit, AfterViewInit {
  private http = inject(HttpClient);
  private toastr = inject(ToastrService);
  public translationService = inject(TranslationService);

  donationAmounts = [5, 25, 50, 100];
  selectedAmount: number | null = null;
  customAmount: number | null = null;
  donorName = '';
  donorEmail = '';
  message = '';
  isAnonymous = false;
  loading = false;
  showAssistant = false;
  
  // Square
  squareLoaded = false;
  squareCard: any = null;
  squareAppId = '';
  squareLocationId = '';
  paymentMethod: 'square' | 'paypal' = 'square';
  
  private isBrowser: boolean;

  constructor(@Inject(PLATFORM_ID) platformId: Object) {
    this.isBrowser = isPlatformBrowser(platformId);
  }

  ngOnInit() {
    if (this.isBrowser) {
      this.loadSquareConfig();
    }
  }

  ngAfterViewInit() {
    // Square will be initialized after config is loaded
  }

  async loadSquareConfig() {
    try {
      const config: any = await this.http.get(`${environment.apiUrl}/square/config`).toPromise();
      this.squareAppId = config.application_id;
      this.squareLocationId = config.location_id;
      
      // Load Square Web Payments SDK
      await this.loadSquareSDK();
    } catch (error) {
      console.error('Failed to load Square config:', error);
    }
  }

  loadSquareSDK(): Promise<void> {
    return new Promise((resolve, reject) => {
      if (typeof Square !== 'undefined') {
        this.initializeSquare();
        resolve();
        return;
      }

      const script = document.createElement('script');
      script.src = 'https://web.squarecdn.com/v1/square.js';
      script.onload = () => {
        this.initializeSquare();
        resolve();
      };
      script.onerror = reject;
      document.head.appendChild(script);
    });
  }

  async initializeSquare() {
    if (!this.squareAppId || !this.squareLocationId) {
      console.error('Square config not loaded');
      return;
    }

    try {
      const payments = Square.payments(this.squareAppId, this.squareLocationId);
      this.squareCard = await payments.card();
      await this.squareCard.attach('#square-card-container');
      this.squareLoaded = true;
      console.log('Square card form initialized');
    } catch (error) {
      console.error('Failed to initialize Square:', error);
    }
  }

  selectAmount(amount: number) {
    this.selectedAmount = amount;
    this.customAmount = null;
  }

  useCustomAmount() {
    this.selectedAmount = null;
  }

  onAmountSelected(amount: number) {
    this.selectAmount(amount);
    const formElement = document.querySelector('[data-testid="donation-form"]');
    if (formElement) {
      formElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    this.toastr.success(`Amount set to $${amount} based on AI recommendation!`);
  }

  getFinalAmount(): number {
    return this.customAmount || this.selectedAmount || 0;
  }

  setPaymentMethod(method: 'square' | 'paypal') {
    this.paymentMethod = method;
  }

  async donate() {
    const amount = this.getFinalAmount();
    
    if (!amount || amount < 1) {
      this.toastr.warning('Please select or enter a donation amount');
      return;
    }

    if (!this.donorEmail && !this.isAnonymous) {
      this.toastr.warning('Please enter your email address');
      return;
    }

    if (this.paymentMethod === 'square') {
      await this.processSquarePayment(amount);
    } else {
      this.processPayPalPayment(amount);
    }
  }

  async processSquarePayment(amount: number) {
    if (!this.squareCard) {
      this.toastr.error('Payment form not loaded. Please refresh the page.');
      return;
    }

    this.loading = true;

    try {
      // Tokenize the card
      const tokenResult = await this.squareCard.tokenize();
      
      if (tokenResult.status === 'OK') {
        // Send to backend
        const response: any = await this.http.post(`${environment.apiUrl}/square/donate`, {
          donor_name: this.isAnonymous ? 'Anonymous Donor' : (this.donorName || 'Supporter'),
          donor_email: this.donorEmail || 'anonymous@jamaica-care.com',
          amount_cents: amount * 100,
          source_id: tokenResult.token,
          note: this.message || undefined
        }).toPromise();

        if (response.success) {
          this.toastr.success('Thank you for your donation!');
          // Reset form
          this.selectedAmount = null;
          this.customAmount = null;
          this.donorName = '';
          this.donorEmail = '';
          this.message = '';
          
          // Redirect to success page
          window.location.href = '/donation/success?payment_id=' + response.payment_id;
        } else {
          this.toastr.error(response.message || 'Payment failed');
        }
      } else {
        const errorMessage = tokenResult.errors?.[0]?.message || 'Card validation failed';
        this.toastr.error(errorMessage);
      }
    } catch (error: any) {
      console.error('Payment error:', error);
      const errorMsg = error.error?.detail || error.message || 'Failed to process donation';
      this.toastr.error(errorMsg);
    } finally {
      this.loading = false;
    }
  }

  processPayPalPayment(amount: number) {
    this.loading = true;
    
    this.http.post(`${environment.apiUrl}/payments/donate`, {
      amount,
      currency: 'USD',
      provider: 'paypal',
      donor_name: this.isAnonymous ? 'Anonymous' : (this.donorName || 'Supporter'),
      donor_email: this.donorEmail || '',
      message: this.message,
      is_anonymous: this.isAnonymous,
      origin_url: window.location.origin
    }).subscribe({
      next: (response: any) => {
        if (response.approval_url) {
          window.location.href = response.approval_url;
        } else {
          this.toastr.error('PayPal redirect URL not received');
          this.loading = false;
        }
      },
      error: (err) => {
        console.error('PayPal error:', err);
        this.toastr.error(err.error?.detail || 'Failed to process PayPal donation');
        this.loading = false;
      }
    });
  }
}
