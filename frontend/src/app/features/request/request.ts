import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';

import { ApiService } from '../../services/api.service';
import { AuthService } from '../../services/auth.service';
import { HelpRequestService } from '../../services/help-request.service';
import { LocationService } from '../../services/location.service';
import { OfferService } from '../../services/offer.service';
import { environment } from '../../environments/environment';

interface Category {
  id: string;
  name: string;
  icon: string;
  color: string;
}

interface UrgencyLevel {
  id: string;
  name: string;
  description: string;
  color: string;
}

@Component({
  selector: 'app-requests',
  templateUrl: './request.html',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  styleUrls: ['./request.css'],
})
export class RequestsComponent implements OnInit {
  private http = inject(HttpClient);
  
  requests: any[] = [];
  isLoading = true;
  isDeleting = false;
  private isVerifyingUser = false;
  
  categories: Category[] = [];
  urgencyLevels: UrgencyLevel[] = [];
  
  form = {
    title: '',
    description: '',
    category: '',
    urgency: 'medium'
  };

  constructor(
    private api: ApiService,
    private helpRequestService: HelpRequestService,
    private authService: AuthService,
    private offerService: OfferService,
    private locationService: LocationService,
  ) {}

  ngOnInit(): void {
    this.loadRequests();
    this.loadCategoriesAndUrgency();
    this.authService.user$.subscribe(() => this.loadRequests());
  }
  
  loadCategoriesAndUrgency(): void {
    this.http.get<{categories: Category[]}>(`${environment.apiUrl}/requests/categories`)
      .subscribe(res => this.categories = res.categories);
    
    this.http.get<{urgency_levels: UrgencyLevel[]}>(`${environment.apiUrl}/requests/urgency-levels`)
      .subscribe(res => this.urgencyLevels = res.urgency_levels);
  }

  get isVolunteer(): boolean {
    return this.authService.user?.role === 'volunteer';
  }

  get isUser(): boolean {
    return this.authService.user?.role === 'user';
  }

  get isAdmin(): boolean {
    return this.authService.user?.role === 'admin';
  }

  loadRequests(): void {
    this.isLoading = true;
    const user = this.authService.user;
    if (!user && this.authService.isLoggedIn() && !this.isVerifyingUser) {
      this.isVerifyingUser = true;
      this.authService.verifyToken().subscribe({
        next: () => {
          this.isVerifyingUser = false;
          this.loadRequests();
        },
        error: () => {
          this.isVerifyingUser = false;
          this.isLoading = false;
          this.requests = [];
        },
      });
      return;
    }

    const source$ =
      user?.role === 'user'
        ? this.helpRequestService.getRequestsByUser(user.id)
        : this.helpRequestService.getHelpRequests();

    source$.subscribe({
      next: (data: any) => {
        this.requests = data;
        this.isLoading = false;
      },
      error: () => {
        this.isLoading = false;
      },
    });
  }

  createRequest(): void {
    if (!this.form.title || !this.form.description) {
      return;
    }

    this.locationService.getCurrentLocation().then((loc) => {
      this.helpRequestService.createRequest({
        title: this.form.title,
        description: this.form.description,
        category: this.form.category || null,
        urgency: this.form.urgency,
        latitude: loc.lat,
        longitude: loc.lng,
      }).subscribe({
        next: () => {
          this.form = { title: '', description: '', category: '', urgency: 'medium' };
          this.loadRequests();
        },
      });
    });
  }
  
  getCategoryById(id: string): Category | undefined {
    return this.categories.find(c => c.id === id);
  }
  
  getUrgencyById(id: string): UrgencyLevel | undefined {
    return this.urgencyLevels.find(u => u.id === id);
  }

  acceptRequest(request: any): void {
    this.offerService.createOffer({ request_id: request.id, message: 'I can help.' }).subscribe({
      next: () => this.loadRequests(),
    });
  }

  deleteRequest(request: any): void {
    if (this.isDeleting) return; // Prevent double clicks
    
    if (!confirm('Delete this request?')) {
      return;
    }
    
    this.isDeleting = true;
    this.helpRequestService.deleteRequest(request.id).subscribe({
      next: () => {
        this.requests = this.requests.filter((item) => item.id !== request.id);
        this.isDeleting = false;
      },
      error: () => {
        this.isDeleting = false;
        alert('Failed to delete request. Please try again.');
      }
    });
  }
}
