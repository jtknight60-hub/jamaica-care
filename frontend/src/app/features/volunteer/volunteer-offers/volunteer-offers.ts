import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { AuthService } from '../../../services/auth.service';
import { HelpRequestService } from '../../../services/help-request.service';
import { OfferService } from '../../../services/offer.service';

@Component({
  selector: 'app-volunteer-offers',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './volunteer-offers.html',
  styleUrls: ['./volunteer-offers.css'],
})
export class VolunteerOffersComponent implements OnInit {
  requests: any[] = [];
  isLoading = true;
  offerMessages: Record<string, string> = {};
  errorMessage = '';

  constructor(
    private helpRequestService: HelpRequestService,
    private offerService: OfferService,
    private authService: AuthService,
  ) {}

  ngOnInit(): void {
    this.loadRequests();
  }

  get isVolunteer(): boolean {
    return this.authService.user?.role === 'volunteer';
  }

  loadRequests(): void {
    this.isLoading = true;
    this.helpRequestService.getHelpRequests().subscribe({
      next: (data: any[]) => {
        this.requests = (data || []).filter((req) => req.status === 'pending');
        this.isLoading = false;
      },
      error: () => {
        this.errorMessage = 'Failed to load requests.';
        this.isLoading = false;
      },
    });
  }

  createOffer(request: any): void {
    const message = this.offerMessages[request.id] || 'I can help.';
    this.offerService.createOffer({ request_id: request.id, message }).subscribe({
      next: () => {
        this.offerMessages[request.id] = '';
        this.loadRequests();
      },
      error: () => {
        this.errorMessage = 'Failed to create offer.';
      },
    });
  }
}
