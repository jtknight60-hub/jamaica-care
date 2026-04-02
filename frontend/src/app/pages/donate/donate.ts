import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { PaymentService } from '../../services/payment.service';
import { ToastrService } from 'ngx-toastr';
import { DonationAssistantComponent } from '../../shared/components/donation-assistant/donation-assistant.component';

@Component({
  selector: 'app-donate',
  standalone: true,
  imports: [CommonModule, FormsModule, DonationAssistantComponent],
  templateUrl: './donate.html',
  styleUrl: './donate.css'
})
export class DonateComponent {
  private paymentService = inject(PaymentService);
  private toastr = inject(ToastrService);

  donationAmounts = [5, 25, 50, 100];
  selectedAmount: number | null = null;
  customAmount: number | null = null;
  donorName = '';
  donorEmail = '';
  message = '';
  isAnonymous = false;
  loading = false;
  showAssistant = false;  // Toggle for donation assistant

  selectAmount(amount: number) {
    this.selectedAmount = amount;
    this.customAmount = null;
  }

  useCustomAmount() {
    this.selectedAmount = null;
  }

  onAmountSelected(amount: number) {
    // Handle amount selected from AI assistant
    this.selectAmount(amount);
    // Scroll to donation form
    const formElement = document.querySelector('[data-testid="donation-form"]');
    if (formElement) {
      formElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    this.toastr.success(`Amount set to $${amount} based on AI recommendation!`);
  }

  getFinalAmount(): number {
    return this.customAmount || this.selectedAmount || 0;
  }

  donate(provider: 'wipay' | 'paypal') {
    const amount = this.getFinalAmount();
    
    if (!amount || amount < 1) {
      this.toastr.warning('Please select or enter a donation amount');
      return;
    }

    this.loading = true;

    this.paymentService.createDonation({
      amount,
      donor_name: this.isAnonymous ? 'Anonymous' : this.donorName,
      donor_email: this.donorEmail,
      message: this.message,
      is_anonymous: this.isAnonymous,
      provider
    }).subscribe({
      next: (response: any) => {
        console.log('Payment response:', response);
        if (provider === 'wipay' && response.url) {
          window.location.href = response.url;
        } else if (provider === 'paypal' && response.approval_url) {
          window.location.href = response.approval_url;
        } else {
          console.error('No redirect URL in response:', response);
          this.toastr.error('Payment redirect URL not received. Please try again.');
          this.loading = false;
        }
      },
      error: (err) => {
        console.error('Payment error:', err);
        const errorMsg = err.error?.detail || err.message || 'Failed to process donation';
        this.toastr.error(errorMsg);
        this.loading = false;
      }
    });
  }
}
