import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { RouterModule } from '@angular/router';

import { HelpRequestService } from '../../../services/help-request.service';
import { LocationService } from '../../../services/location.service';
import { OfferService } from '../../../services/offer.service';
import { SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';
import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-volunteer-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './volunteer-dashboard.html',
  styleUrls: ['./volunteer-dashboard.css'],
})
export class VolunteerDashboardComponent implements OnInit {
  requests: any[] = [];
  activeRequest: any | null = null;
  user: any = null;

  constructor(
    private helpRequestService: HelpRequestService,
    private offerService: OfferService,
    private locationService: LocationService,
    private socketService: SocketService,
    private userService: UserService,
    private authService: AuthService,
  ) {}

  ngOnInit(): void {
    this.loadRequests();
    this.loadUserProfile();
  }

  loadUserProfile(): void {
    this.user = this.authService.getUser();
  }

  loadRequests(): void {
    this.helpRequestService.getHelpRequests().subscribe({
      next: (data) => (this.requests = data),
      error: () => (this.requests = []),
    });
  }

  acceptRequest(request: any): void {
    this.offerService.createOffer({ requestId: request.id, message: 'I can help.' }).subscribe({
      next: () => {
        this.activeRequest = request;
        this.startTracking(request.userId);
      },
    });
  }

  startTracking(roomId: string): void {
    this.socketService.joinRoom(roomId);

    this.locationService.watchLocation((loc) => {
      this.userService.updateLocation(loc.lat, loc.lng).subscribe();
      this.socketService.sendLocation(roomId, loc);
    });
  }
}
