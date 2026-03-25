import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';

import { ApiService } from '../../services/api.service';
import { AuthService } from '../../services/auth.service';
import { HelpRequestService } from '../../services/help-request.service';
import { LocationService } from '../../services/location.service';
import { OfferService } from '../../services/offer.service';

@Component({
  selector: 'app-requests',
  templateUrl: './request.html',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  styleUrls: ['./request.css'],
})
export class RequestsComponent implements OnInit {
  requests: any[] = [];
  isLoading = true;
  isDeleting = false;
  private isVerifyingUser = false;
  form = {
    title: '',
    description: '',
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
    this.authService.user$.subscribe(() => this.loadRequests());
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
        latitude: loc.lat,
        longitude: loc.lng,
      }).subscribe({
        next: () => {
          this.form = { title: '', description: '' };
          this.loadRequests();
        },
      });
    });
  }

  acceptRequest(request: any): void {
    this.offerService.createOffer({ requestId: request.id, message: 'I can help.' }).subscribe({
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
