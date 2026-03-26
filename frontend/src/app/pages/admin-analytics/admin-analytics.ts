import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { RouterModule } from '@angular/router';
import { environment } from '../../environments/environment';

interface Analytics {
  users: {
    total: number;
    new_last_30_days: number;
    by_role: { [key: string]: number };
  };
  requests: {
    total: number;
    by_status: { [key: string]: number };
    by_parish: { [key: string]: number };
  };
  offers: {
    total: number;
    by_status: { [key: string]: number };
  };
  revenue: {
    total: number;
    last_30_days: number;
    by_type: { [key: string]: number };
    active_subscriptions: number;
  };
  recent_transactions: Array<{
    id: string;
    amount: number;
    payment_type: string;
    status: string;
    created_at: string;
  }>;
}

@Component({
  selector: 'app-admin-analytics',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './admin-analytics.html',
  styleUrl: './admin-analytics.css'
})
export class AdminAnalyticsComponent implements OnInit {
  private http = inject(HttpClient);
  private cdr = inject(ChangeDetectorRef);
  
  analytics: Analytics | null = null;
  loading = true;
  error = '';

  ngOnInit() {
    this.loadAnalytics();
  }

  loadAnalytics() {
    this.loading = true;
    this.error = '';
    
    this.http.get<Analytics>(`${environment.apiUrl}/admin/analytics`)
      .subscribe({
        next: (data) => {
          this.analytics = data;
          this.loading = false;
          this.cdr.detectChanges();  // Force change detection
        },
        error: (err) => {
          console.error('Analytics error:', err);
          this.error = err.error?.detail || err.message || 'Failed to load analytics';
          this.loading = false;
          this.cdr.detectChanges();  // Force change detection
        }
      });
  }

  getStatusColor(status: string): string {
    const colors: { [key: string]: string } = {
      'pending': 'warning',
      'accepted': 'info',
      'completed': 'success',
      'cancelled': 'secondary',
      'rejected': 'danger',
      'active': 'success',
      'expired': 'secondary'
    };
    return colors[status] || 'secondary';
  }

  getPaymentTypeLabel(type: string): string {
    const labels: { [key: string]: string } = {
      'premium_monthly': 'Premium Monthly',
      'premium_yearly': 'Premium Yearly',
      'donation': 'Donations',
      'featured_request': 'Featured Listings',
      'transaction_fee': 'Transaction Fees'
    };
    return labels[type] || type;
  }
}
