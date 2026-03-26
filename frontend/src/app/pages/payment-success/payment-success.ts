import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { PaymentService } from '../../services/payment.service';

@Component({
  selector: 'app-payment-success',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './payment-success.html',
  styleUrl: './payment-success.css'
})
export class PaymentSuccessComponent implements OnInit {
  private route = inject(ActivatedRoute);
  private paymentService = inject(PaymentService);

  loading = true;
  status = 'checking';
  paymentStatus = '';
  amount = 0;
  currency = 'usd';
  provider = '';
  orderId = '';
  pollAttempts = 0;
  maxPollAttempts = 5;

  ngOnInit() {
    this.route.queryParams.subscribe(params => {
      const transactionId = params['transaction_id'] || params['session_id'];
      const paypalOrderId = params['token'];
      this.provider = params['provider'] || 'wipay';

      if (transactionId) {
        this.pollWiPayStatus(transactionId);
      } else if (paypalOrderId || this.provider === 'paypal') {
        this.orderId = paypalOrderId || params['PayerID'];
        this.capturePayPal(this.orderId);
      } else {
        this.status = 'error';
        this.loading = false;
      }
    });
  }

  pollWiPayStatus(transactionId: string) {
    this.paymentService.checkWiPayStatus(transactionId).subscribe({
      next: (response) => {
        this.paymentStatus = response.payment_status;
        this.amount = response.amount;
        this.currency = response.currency;
        
        if (response.payment_status === 'paid') {
          this.status = 'success';
          this.loading = false;
        } else if (response.status === 'expired') {
          this.status = 'expired';
          this.loading = false;
        } else if (this.pollAttempts < this.maxPollAttempts) {
          this.pollAttempts++;
          setTimeout(() => this.pollWiPayStatus(transactionId), 2000);
        } else {
          this.status = 'pending';
          this.loading = false;
        }
      },
      error: (err) => {
        this.status = 'error';
        this.loading = false;
      }
    });
  }

  capturePayPal(orderId: string) {
    this.paymentService.capturePayPalOrder(orderId).subscribe({
      next: (response) => {
        if (response.status === 'COMPLETED') {
          this.status = 'success';
        } else {
          this.status = 'pending';
        }
        this.loading = false;
      },
      error: (err) => {
        this.status = 'error';
        this.loading = false;
      }
    });
  }
}
