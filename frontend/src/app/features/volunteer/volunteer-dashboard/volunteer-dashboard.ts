import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { Router, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

import { HelpRequestService } from '../../../services/help-request.service';
import { LocationService } from '../../../services/location.service';
import { OfferService } from '../../../services/offer.service';
import { SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';
import { AuthService } from '../../../services/auth.service';
import { TranslationService } from '../../../services/translation.service';
import { ReviewModalComponent } from '../../../shared/components/review-modal/review-modal';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-volunteer-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, ReviewModalComponent],
  templateUrl: './volunteer-dashboard.html',
  styleUrls: ['./volunteer-dashboard.css'],
})
export class VolunteerDashboardComponent implements OnInit {
  public translationService = inject(TranslationService);
  requests: any[] = [];
  filteredRequests: any[] = [];
  myAcceptedRequests: any[] = [];
  activeRequest: any | null = null;
  user: any = null;
  filterParish = '';
  isAccepting = false;
  acceptingRequestId = '';
  expandedRequestId: string | null = null;
  
  // Review modal state
  showReviewModal = false;
  reviewUserId = '';
  reviewUserName = '';
  reviewRequestId: string | null = null;

  parishes = [
    { id: 'kingston', name: 'Kingston' },
    { id: 'st_andrew', name: 'St. Andrew' },
    { id: 'st_thomas', name: 'St. Thomas' },
    { id: 'portland', name: 'Portland' },
    { id: 'st_mary', name: 'St. Mary' },
    { id: 'st_ann', name: 'St. Ann' },
    { id: 'trelawny', name: 'Trelawny' },
    { id: 'st_james', name: 'St. James' },
    { id: 'hanover', name: 'Hanover' },
    { id: 'westmoreland', name: 'Westmoreland' },
    { id: 'st_elizabeth', name: 'St. Elizabeth' },
    { id: 'manchester', name: 'Manchester' },
    { id: 'clarendon', name: 'Clarendon' },
    { id: 'st_catherine', name: 'St. Catherine' }
  ];

  constructor(
    private helpRequestService: HelpRequestService,
    private offerService: OfferService,
    private locationService: LocationService,
    private socketService: SocketService,
    private userService: UserService,
    private authService: AuthService,
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadUserProfile();
    this.loadRequests();
    this.loadMyAcceptedRequests();
  }

  loadUserProfile(): void {
    this.user = this.authService.user;
    if (!this.user) {
      this.authService.verifyToken().subscribe({
        next: (response) => {
          this.user = response.user;
          // Set default filter to user's parish
          if (this.user?.parish) {
            this.filterParish = this.user.parish;
            this.filterRequests();
          }
        }
      });
    } else if (this.user?.parish) {
      this.filterParish = this.user.parish;
    }
  }

  loadRequests(): void {
    this.helpRequestService.getHelpRequests().subscribe({
      next: (data) => {
        // Filter to only show pending requests
        this.requests = data.filter((r: any) => r.status === 'pending');
        this.filterRequests();
      },
      error: () => (this.requests = []),
    });
  }

  loadMyAcceptedRequests(): void {
    this.http.get<any[]>(`${environment.apiUrl}/volunteer/my-requests`).subscribe({
      next: (data) => {
        this.myAcceptedRequests = data;
      },
      error: () => {
        this.myAcceptedRequests = [];
      }
    });
  }

  filterRequests(): void {
    if (this.filterParish) {
      this.filteredRequests = this.requests.filter(r => r.parish === this.filterParish);
    } else {
      this.filteredRequests = [...this.requests];
    }
  }

  toggleRequestDetails(request: any): void {
    if (this.expandedRequestId === request.id) {
      this.expandedRequestId = null;
    } else {
      this.expandedRequestId = request.id;
    }
  }

  acceptRequest(request: any): void {
    if (!this.user?.is_verified) return;
    
    this.isAccepting = true;
    this.acceptingRequestId = request.id;

    this.offerService.createOffer({ 
      request_id: request.id, 
      message: 'I would like to help with this request.' 
    }).subscribe({
      next: (response: any) => {
        this.activeRequest = request;
        this.startTracking(request.user_id || request.userId);
        
        // Move request to accepted list with offer_id
        const acceptedRequest = { ...request, offer_id: response.id };
        this.myAcceptedRequests.push(acceptedRequest);
        this.requests = this.requests.filter(r => r.id !== request.id);
        this.filterRequests();
        
        // Send automated message to user
        this.sendAcceptanceMessage(request);
        
        this.isAccepting = false;
        this.acceptingRequestId = '';
        this.expandedRequestId = null;
        
        // Show success feedback
        alert(`You've accepted "${request.title}"! The user has been notified.`);
      },
      error: (err) => {
        this.isAccepting = false;
        this.acceptingRequestId = '';
        if (err.status === 409) {
          alert('You have already offered to help with this request.');
        } else {
          alert('Failed to accept request. Please try again.');
        }
      }
    });
  }

  private sendAcceptanceMessage(request: any): void {
    const userId = request.user_id || request.userId;
    if (!userId) return;
    
    const volunteerName = this.user?.name || 'A volunteer';
    const message = `Hi! ${volunteerName} has accepted your help request "${request.title}". Is your current location correct? I'm on my way to help you!`;
    
    this.http.post(`${environment.apiUrl}/messages`, {
      recipient_id: userId,
      content: message,
      request_id: request.id
    }).subscribe({
      next: () => console.log('Acceptance message sent'),
      error: (err) => console.error('Failed to send acceptance message', err)
    });
  }

  openMessaging(request: any): void {
    const userId = request.user_id || request.userId;
    if (userId) {
      // Navigate to messages and start/continue conversation with user
      this.router.navigate(['/messages'], { queryParams: { userId: userId, requestId: request.id } });
    }
  }

  completeRequest(request: any): void {
    this.http.post(`${environment.apiUrl}/offers/${request.offer_id}/complete`, {}).subscribe({
      next: () => {
        this.myAcceptedRequests = this.myAcceptedRequests.filter(r => r.id !== request.id);
        if (this.activeRequest?.id === request.id) {
          this.stopTracking();
        }
        
        // Show review modal for the user
        this.reviewUserId = request.user_id;
        this.reviewUserName = request.user_name || 'User';
        this.reviewRequestId = request.id;
        this.showReviewModal = true;
      }
    });
  }

  onReviewClosed(): void {
    this.showReviewModal = false;
    this.reviewUserId = '';
    this.reviewUserName = '';
    this.reviewRequestId = null;
  }

  onReviewSubmitted(review: any): void {
    console.log('Review submitted:', review);
    // Optionally refresh data or show success message
  }

  cancelAcceptance(request: any): void {
    if (confirm('Are you sure you want to cancel helping with this request?')) {
      this.http.delete(`${environment.apiUrl}/offers/${request.offer_id}`).subscribe({
        next: () => {
          this.myAcceptedRequests = this.myAcceptedRequests.filter(r => r.id !== request.id);
          // Move back to available requests
          request.status = 'pending';
          this.requests.push(request);
          this.filterRequests();
          
          if (this.activeRequest?.id === request.id) {
            this.stopTracking();
          }
        }
      });
    }
  }

  viewDetails(request: any): void {
    this.router.navigate(['/request-details', request.id]);
  }

  startTracking(roomId: string): void {
    this.socketService.joinRoom(roomId);

    this.locationService.watchLocation((loc) => {
      this.userService.updateLocation(loc.lat, loc.lng).subscribe();
      this.socketService.sendLocation(roomId, loc);
    });
  }

  stopTracking(): void {
    this.activeRequest = null;
    this.locationService.stopTracking();
  }

  formatTimeAgo(dateString: string): string {
    if (!dateString) return 'Recently';
    
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);
    
    if (seconds < 60) return 'just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`;
    return `${Math.floor(seconds / 86400)} days ago`;
  }

  getUserPoints(): number {
    return (this.user as any)?.volunteer_stats?.points || 0;
  }

  getUserLevel(): number {
    return (this.user as any)?.volunteer_stats?.level || 1;
  }
}
