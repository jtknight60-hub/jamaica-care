import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { PaymentService, PaymentPlan, PaymentPlansResponse } from '../../services/payment.service';
import { AuthService } from '../../services/auth.service';
import { ToastrService } from 'ngx-toastr';
import { TranslationService } from '../../services/translation.service';

@Component({
  selector: 'app-pricing',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './pricing.html',
  styleUrl: './pricing.css'
})
export class PricingComponent implements OnInit {
  private paymentService = inject(PaymentService);
  private authService = inject(AuthService);
  private toastr = inject(ToastrService);
  public translationService = inject(TranslationService);

  plans: { [key: string]: PaymentPlan } = {};
  transactionFee: number = 5;
  isLoggedIn = false;
  loading = false;
  selectedPlan: string | null = null;

  ngOnInit() {
    this.isLoggedIn = this.authService.isLoggedIn();
    this.loadPlans();
  }

  loadPlans() {
    this.paymentService.getPlans().subscribe({
      next: (response: PaymentPlansResponse) => {
        this.plans = response.plans;
        this.transactionFee = response.transaction_fee_percent;
      },
      error: (err) => {
        console.error('Failed to load plans:', err);
      }
    });
  }

  subscribe(planId: string) {
    if (!this.isLoggedIn) {
      this.toastr.warning('Please login to subscribe');
      return;
    }

    this.loading = true;
    this.selectedPlan = planId;

    this.paymentService.createPayPalOrder(planId).subscribe({
      next: (response) => {
        if (response.approval_url) {
          window.location.href = response.approval_url;
        }
      },
      error: (err) => {
        this.toastr.error('Failed to initiate payment');
        this.loading = false;
      }
    });
  }
}
