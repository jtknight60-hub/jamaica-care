import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface PaymentPlan {
  name: string;
  amount: number;
  currency: string;
  interval: string;
}

export interface PaymentPlansResponse {
  plans: { [key: string]: PaymentPlan };
  transaction_fee_percent: number;
  providers: string[];
}

export interface WiPayCheckoutResponse {
  url: string;
  transaction_id: string;
}

export interface PayPalOrderResponse {
  order_id: string;
  approval_url: string;
}

export interface PaymentStatusResponse {
  status: string;
  payment_status: string;
  amount: number;
  currency: string;
}

export interface Transaction {
  id: string;
  amount: number;
  currency: string;
  payment_type: string;
  payment_provider: string;
  status: string;
  created_at: string;
}

export interface Subscription {
  id: string;
  plan_id: string;
  status: string;
  payment_provider: string;
  current_period_start: string;
  current_period_end: string;
  created_at: string;
}

@Injectable({
  providedIn: 'root'
})
export class PaymentService {
  private http = inject(HttpClient);
  private apiUrl = environment.apiUrl;

  getPlans(): Observable<PaymentPlansResponse> {
    return this.http.get<PaymentPlansResponse>(`${this.apiUrl}/payments/plans`);
  }

  // WiPay (Caribbean payment gateway)
  createWiPayCheckout(planId: string): Observable<WiPayCheckoutResponse> {
    return this.http.post<WiPayCheckoutResponse>(`${this.apiUrl}/payments/wipay/checkout`, {
      plan_id: planId,
      provider: 'wipay',
      origin_url: window.location.origin
    });
  }

  checkWiPayStatus(transactionId: string): Observable<PaymentStatusResponse> {
    return this.http.get<PaymentStatusResponse>(`${this.apiUrl}/payments/wipay/status/${transactionId}`);
  }

  // PayPal
  createPayPalOrder(planId: string): Observable<PayPalOrderResponse> {
    return this.http.post<PayPalOrderResponse>(`${this.apiUrl}/payments/paypal/create-order`, {
      plan_id: planId,
      provider: 'paypal',
      origin_url: window.location.origin
    });
  }

  capturePayPalOrder(orderId: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/payments/paypal/capture/${orderId}`, {});
  }

  // Donations
  createDonation(data: {
    amount?: number;
    plan_id?: string;
    donor_name?: string;
    donor_email?: string;
    message?: string;
    is_anonymous?: boolean;
    provider: string;
  }): Observable<WiPayCheckoutResponse | PayPalOrderResponse> {
    return this.http.post<any>(`${this.apiUrl}/payments/donate`, {
      ...data,
      origin_url: window.location.origin
    });
  }

  // Feature Request
  featureRequest(requestId: string, provider: string): Observable<WiPayCheckoutResponse> {
    return this.http.post<WiPayCheckoutResponse>(`${this.apiUrl}/payments/feature-request`, {
      request_id: requestId,
      provider,
      origin_url: window.location.origin
    });
  }

  // Complete request with fee
  completeRequest(requestId: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/payments/complete-request/${requestId}`, {});
  }

  // User transactions
  getMyTransactions(): Observable<Transaction[]> {
    return this.http.get<Transaction[]>(`${this.apiUrl}/payments/transactions`);
  }

  // User subscriptions
  getMySubscriptions(): Observable<Subscription[]> {
    return this.http.get<Subscription[]>(`${this.apiUrl}/subscriptions/my`);
  }
}
