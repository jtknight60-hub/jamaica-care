import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';

import { AuthService } from '../../services/auth.service';
import { OfferService } from '../../services/offer.service';

@Component({
  selector: 'app-offers',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './offers.html',
  styleUrls: ['./offers.css'],
})
export class OffersComponent implements OnInit {
  offers: any[] = [];

  constructor(
    private offerService: OfferService,
    private authService: AuthService,
  ) {}

  ngOnInit(): void {
    this.loadOffers();
  }

  get isUser(): boolean {
    return this.authService.user?.role === 'user';
  }

  get isVolunteer(): boolean {
    return this.authService.user?.role === 'volunteer';
  }

  get isAdmin(): boolean {
    return this.authService.user?.role === 'admin';
  }

  loadOffers(): void {
    this.offerService.getOffers().subscribe({
      next: (data) => (this.offers = data),
      error: () => (this.offers = []),
    });
  }

  acceptOffer(offer: any): void {
    this.offerService.updateOffer(offer.id, 'accepted').subscribe({
      next: () => {
        this.offers = this.offers.map((item) =>
          item.id === offer.id ? { ...item, status: 'accepted' } : item,
        );
      },
    });
  }

  declineOffer(offer: any): void {
    this.offerService.updateOffer(offer.id, 'rejected').subscribe({
      next: () => {
        if (this.isUser) {
          this.offers = this.offers.filter((item) => item.id !== offer.id);
        } else {
          this.offers = this.offers.map((item) =>
            item.id === offer.id ? { ...item, status: 'rejected' } : item,
          );
        }
      },
    });
  }
}
