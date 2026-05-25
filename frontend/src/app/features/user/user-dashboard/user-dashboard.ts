import { CommonModule } from '@angular/common';
import { Component, OnInit, OnDestroy, ChangeDetectorRef, inject } from '@angular/core';
import { GoogleMap, MapMarker } from '@angular/google-maps';
import { Router, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

import { AuthService } from '../../../services/auth.service';
import { LocationService } from '../../../services/location.service';
import { LiveLocation, SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';
import { HelpRequestService } from '../../../services/help-request.service';
import { TranslationService } from '../../../services/translation.service';
import { ReviewModalComponent } from '../../../shared/components/review-modal/review-modal';
import { environment } from '../../../environments/environment';

// Declare the global loadGoogleMaps function
declare global {
  interface Window {
    loadGoogleMaps: () => Promise<void>;
  }
}

@Component({
  standalone: true,
  imports: [CommonModule, RouterModule, GoogleMap, MapMarker, FormsModule, ReviewModalComponent],
  templateUrl: './user-dashboard.html',
  styleUrls: ['./user-dashboard.css'],
})
export class UserDashboardComponent implements OnInit, OnDestroy {
  public translationService = inject(TranslationService);
  center: google.maps.LatLngLiteral = { lat: 18.0179, lng: -76.8099 };
  zoom = 14;
  geoError = '';
  private map: google.maps.Map | null = null;
  private infoWindow: google.maps.InfoWindow | null = null;

  // Google Maps loading state
  isMapReady = false;
  mapLoadError = '';

  nearbyVolunteers: Array<{ id: string; name: string; distance: number; latitude?: number; longitude?: number }> = [];
  volunteerLiveLocation: LiveLocation | null = null;

  // Request management
  showCreateRequest = false;
  requestForm = { title: '', description: '' };
  isCreatingRequest = false;
  requestMessage = '';
  myRequests: any[] = [];
  isLoadingRequests = true;
  deletingRequestId: string | null = null;
  
  // Review modal state
  showReviewModal = false;
  reviewVolunteerId = '';
  reviewVolunteerName = '';
  reviewRequestId: string | null = null;

  // Live location sharing
  isSharingLocation = false;
  private locationShareInterval: any = null;

  constructor(
    private locationService: LocationService,
    private userService: UserService,
    private socketService: SocketService,
    private authService: AuthService,
    private helpRequestService: HelpRequestService,
    private http: HttpClient,
    private cdr: ChangeDetectorRef,
    private router: Router,
  ) {}

  ngOnInit(): void {
    const userId = this.authService.user?.id || JSON.parse(localStorage.getItem('user') || '{}')?.id;
    if (userId) {
      this.socketService.joinRoom(userId);
    }

    this.loadMyRequests();
    this.initializeMap();

    this.locationService
      .getCurrentLocation()
      .then((loc) => {
        this.center = loc;
        this.geoError = '';

        this.userService.updateLocation(loc.lat, loc.lng).subscribe();
        this.loadNearbyVolunteers();
      })
      .catch(() => {
        this.geoError =
          'Location access is blocked. Enable location permissions to show your live location.';
      });

    this.locationService.watchLocation((loc) => {
      this.center = loc;
      this.userService.updateLocation(loc.lat, loc.lng).subscribe();
    });

    this.socketService.onLiveLocation().subscribe((loc) => {
      this.volunteerLiveLocation = loc;
    });
  }

  getUserFirstName(): string {
    const user = this.authService.user || JSON.parse(localStorage.getItem('user') || '{}');
    if (user && user.name) {
      return user.name.split(' ')[0];
    }
    return 'User';
  }

  async initializeMap(): Promise<void> {
    try {
      // Load Google Maps API on demand
      if (window.loadGoogleMaps) {
        await window.loadGoogleMaps();
      }
      this.isMapReady = true;
      this.cdr.detectChanges();
    } catch (error) {
      console.error('Failed to load Google Maps:', error);
      this.mapLoadError = 'Unable to load map. Please refresh the page.';
      this.cdr.detectChanges();
    }
  }

  ngOnDestroy(): void {
    this.stopLocationSharing();
  }

  loadMyRequests(): void {
    this.isLoadingRequests = true;
    // Try to get user from authService first, then fallback to localStorage
    const user = this.authService.user || JSON.parse(localStorage.getItem('user') || 'null');
    if (user && user.id) {
      this.helpRequestService.getRequestsByUser(user.id).subscribe({
        next: (data: any) => {
          this.myRequests = data.slice(0, 5); // Show only 5 most recent
          this.isLoadingRequests = false;
          this.cdr.detectChanges();
        },
        error: () => {
          this.isLoadingRequests = false;
          this.cdr.detectChanges();
        },
      });
    } else {
      this.isLoadingRequests = false;
      this.cdr.detectChanges();
    }
  }

  createRequest(): void {
    if (!this.requestForm.title || !this.requestForm.description) {
      this.requestMessage = 'Please fill in both title and description.';
      return;
    }

    this.isCreatingRequest = true;
    this.requestMessage = '';

    this.locationService.getCurrentLocation().then((loc) => {
      this.helpRequestService.createRequest({
        title: this.requestForm.title,
        description: this.requestForm.description,
        latitude: loc.lat,
        longitude: loc.lng,
      }).subscribe({
        next: () => {
          this.requestMessage = 'Request created successfully!';
          this.requestForm = { title: '', description: '' };
          this.isCreatingRequest = false;
          this.loadMyRequests();
          setTimeout(() => {
            this.showCreateRequest = false;
            this.requestMessage = '';
          }, 2000);
        },
        error: () => {
          this.requestMessage = 'Failed to create request. Please try again.';
          this.isCreatingRequest = false;
        },
      });
    }).catch(() => {
      // Create without location if not available
      this.helpRequestService.createRequest({
        title: this.requestForm.title,
        description: this.requestForm.description,
      }).subscribe({
        next: () => {
          this.requestMessage = 'Request created successfully!';
          this.requestForm = { title: '', description: '' };
          this.isCreatingRequest = false;
          this.loadMyRequests();
          setTimeout(() => {
            this.showCreateRequest = false;
            this.requestMessage = '';
          }, 2000);
        },
        error: () => {
          this.requestMessage = 'Failed to create request. Please try again.';
          this.isCreatingRequest = false;
        },
      });
    });
  }

  deleteRequest(request: any): void {
    if (!confirm('Are you sure you want to delete this request?')) {
      return;
    }
    this.deletingRequestId = request.id;
    this.helpRequestService.deleteRequest(request.id).subscribe({
      next: () => {
        this.myRequests = this.myRequests.filter(r => r.id !== request.id);
        this.deletingRequestId = null;
      },
      error: () => {
        this.deletingRequestId = null;
        alert('Failed to delete request. Please try again.');
      },
    });
  }

  toggleLocationSharing(): void {
    if (this.isSharingLocation) {
      this.stopLocationSharing();
    } else {
      this.startLocationSharing();
    }
  }

  startLocationSharing(): void {
    this.isSharingLocation = true;
    
    // Share location immediately
    this.shareCurrentLocation();
    
    // Then share every 10 seconds
    this.locationShareInterval = setInterval(() => {
      this.shareCurrentLocation();
    }, 10000);
  }

  stopLocationSharing(): void {
    this.isSharingLocation = false;
    if (this.locationShareInterval) {
      clearInterval(this.locationShareInterval);
      this.locationShareInterval = null;
    }
  }

  private shareCurrentLocation(): void {
    const token = localStorage.getItem('token');
    if (!token) return;

    this.locationService.getCurrentLocation().then((loc) => {
      this.http.post(`${environment.apiUrl}/user/location`, {
        latitude: loc.lat,
        longitude: loc.lng
      }, {
        headers: { Authorization: `Bearer ${token}` }
      }).subscribe();
    }).catch(() => {});
  }

  loadNearbyVolunteers(): void {
    this.userService.getNearbyVolunteers().subscribe({
      next: (vols) => (this.nearbyVolunteers = vols),
      error: () => (this.nearbyVolunteers = []),
    });
  }

  onMapReady(mapInstance: google.maps.Map): void {
    this.map = mapInstance;
    this.infoWindow = new google.maps.InfoWindow();

    if (!navigator.geolocation) {
      this.handleLocationError(false, this.map?.getCenter() ?? null);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const pos = {
          lat: position.coords.latitude,
          lng: position.coords.longitude,
        };
        this.center = pos;
        this.map?.setCenter(pos);
        this.infoWindow?.setPosition(pos);
        this.infoWindow?.setContent('Location found.');
        this.infoWindow?.open(this.map);
      },
      () => {
        this.handleLocationError(true, this.map?.getCenter() ?? null);
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      },
    );
  }

  private handleLocationError(browserHasGeolocation: boolean, pos: google.maps.LatLng | null): void {
    this.geoError = browserHasGeolocation
      ? 'Error: The Geolocation service failed.'
      : "Error: Your browser doesn't support geolocation.";

    if (this.infoWindow && this.map && pos) {
      this.infoWindow.setPosition(pos);
      this.infoWindow.setContent(this.geoError);
      this.infoWindow.open(this.map);
    }
  }

  // Review functionality
  openReviewModal(request: any): void {
    if (request.volunteer_id && request.volunteer_name) {
      this.reviewVolunteerId = request.volunteer_id;
      this.reviewVolunteerName = request.volunteer_name;
      this.reviewRequestId = request.id;
      this.showReviewModal = true;
    }
  }

  onReviewClosed(): void {
    this.showReviewModal = false;
    this.reviewVolunteerId = '';
    this.reviewVolunteerName = '';
    this.reviewRequestId = null;
  }

  onReviewSubmitted(review: any): void {
    console.log('Review submitted:', review);
    // Mark request as reviewed locally
    const req = this.myRequests.find(r => r.id === this.reviewRequestId);
    if (req) {
      req.reviewed = true;
    }
    this.loadMyRequests();
  }

  // Mark request as complete
  markRequestComplete(request: any): void {
    if (!confirm('Mark this request as completed? You\'ll be able to leave a review for the volunteer.')) {
      return;
    }
    
    this.http.put(`${environment.apiUrl}/requests/${request.id}`, {
      status: 'completed'
    }).subscribe({
      next: () => {
        // Update local state
        request.status = 'completed';
        this.cdr.detectChanges();
        
        // Open review modal for the volunteer
        if (request.volunteer_id) {
          this.reviewVolunteerId = request.volunteer_id;
          this.reviewVolunteerName = request.volunteer_name || 'Volunteer';
          this.reviewRequestId = request.id;
          this.showReviewModal = true;
        }
      },
      error: () => {
        alert('Failed to mark request as complete. Please try again.');
      }
    });
  }

  // Open messaging with volunteer
  openMessaging(request: any): void {
    if (request.volunteer_id) {
      this.router.navigate(['/messages'], { queryParams: { userId: request.volunteer_id, requestId: request.id } });
    }
  }
}
