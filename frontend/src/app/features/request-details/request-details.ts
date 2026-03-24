import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, ChangeDetectorRef, ChangeDetectionStrategy } from '@angular/core';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { environment } from '../../environments/environment';
import { AuthService } from '../../services/auth.service';
import { MatchedVolunteersComponent } from '../../shared/components/matched-volunteers/matched-volunteers';

interface HelpRequest {
  id: string;
  title: string;
  description: string;
  status: string;
  budget?: number;
  is_featured: boolean;
  parish?: string;
  latitude?: number;
  longitude?: number;
  user_id: string;
  created_at: string;
  User?: {
    id: string;
    name: string;
    email: string;
  };
}

interface Offer {
  id: string;
  message: string;
  status: string;
  user_id: string;
  request_id: string;
  created_at: string;
  User?: {
    id: string;
    name: string;
  };
}

@Component({
  selector: 'app-request-details',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, MatchedVolunteersComponent],
  templateUrl: './request-details.html',
  styleUrls: ['./request-details.css'],
  changeDetection: ChangeDetectionStrategy.OnPush
})
export class RequestDetails implements OnInit {
  private route = inject(ActivatedRoute);
  private http = inject(HttpClient);
  private authService = inject(AuthService);
  private cdr = inject(ChangeDetectorRef);

  requestId: string | null = null;
  request: HelpRequest | null = null;
  offers: Offer[] = [];
  loading = true;
  loadingOffers = false;
  error: string | null = null;
  
  // Cache computed values
  isOwner = false;
  canManage = false;

  ngOnInit(): void {
    this.requestId = this.route.snapshot.paramMap.get('id');
    if (this.requestId) {
      this.loadRequest();
      this.loadOffers();
    }
  }

  private updateComputedValues(): void {
    this.isOwner = this.request?.user_id === this.authService.user?.id;
    this.canManage = this.isOwner || this.authService.user?.role === 'admin';
  }

  get isVolunteer(): boolean {
    return this.authService.user?.role === 'volunteer';
  }

  get isAdmin(): boolean {
    return this.authService.user?.role === 'admin';
  }

  loadRequest(): void {
    this.loading = true;
    this.cdr.markForCheck();
    
    this.http.get<HelpRequest>(`${environment.apiUrl}/requests/${this.requestId}`).subscribe({
      next: (data) => {
        this.request = data;
        this.loading = false;
        this.updateComputedValues();
        this.cdr.markForCheck();
      },
      error: (err) => {
        this.error = err.error?.detail || 'Failed to load request';
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }

  loadOffers(): void {
    this.loadingOffers = true;
    this.cdr.markForCheck();
    
    this.http.get<Offer[]>(`${environment.apiUrl}/offers/request/${this.requestId}`).subscribe({
      next: (data) => {
        this.offers = data;
        this.loadingOffers = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.offers = [];
        this.loadingOffers = false;
        this.cdr.markForCheck();
      }
    });
  }

  getStatusBadgeClass(status: string): string {
    switch (status) {
      case 'pending': return 'bg-warning text-dark';
      case 'accepted': return 'bg-info';
      case 'completed': return 'bg-success';
      case 'cancelled': return 'bg-danger';
      default: return 'bg-secondary';
    }
  }

  formatParish(parish: string | null | undefined): string {
    if (!parish) return 'Not specified';
    return parish.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }

  formatDate(dateStr: string | null | undefined): string {
    if (!dateStr) return '';
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  acceptOffer(offer: Offer): void {
    if (!confirm('Accept this volunteer\'s offer?')) return;
    
    this.http.put(`${environment.apiUrl}/offers/${offer.id}`, { status: 'accepted' }).subscribe({
      next: () => {
        this.loadOffers();
        this.loadRequest();
      },
      error: () => {
        alert('Failed to accept offer');
      }
    });
  }

  rejectOffer(offer: Offer): void {
    if (!confirm('Reject this offer?')) return;
    
    this.http.put(`${environment.apiUrl}/offers/${offer.id}`, { status: 'rejected' }).subscribe({
      next: () => {
        this.loadOffers();
      },
      error: () => {
        alert('Failed to reject offer');
      }
    });
  }

  markCompleted(): void {
    if (!confirm('Mark this request as completed?')) return;
    
    this.http.put(`${environment.apiUrl}/requests/${this.requestId}`, { status: 'completed' }).subscribe({
      next: () => {
        this.loadRequest();
      },
      error: () => {
        alert('Failed to update request');
      }
    });
  }
}
