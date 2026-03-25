import { Component, OnInit, OnDestroy, inject, AfterViewInit, ElementRef, ViewChild, ChangeDetectorRef, NgZone } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { interval, Subscription } from 'rxjs';
import { LocationService, VolunteerLocation } from '../../services/location.service';
import { AuthService } from '../../services/auth.service';

declare var google: any;

interface MapUser {
  id: string;
  name: string;
  role: string;
  parish: string;
  latitude: number;
  longitude: number;
  is_verified?: boolean;
  avatar_url?: string;
}

interface MapRequest {
  id: string;
  title: string;
  status: string;
  parish: string;
  latitude: number;
  longitude: number;
  user_name: string;
  is_featured: boolean;
}

@Component({
  selector: 'app-live-map',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './live-map.html',
  styleUrl: './live-map.css'
})
export class LiveMapComponent implements OnInit, OnDestroy, AfterViewInit {
  @ViewChild('mapContainer', { static: false }) mapContainer!: ElementRef;
  
  private http = inject(HttpClient);
  private cdr = inject(ChangeDetectorRef);
  private ngZone = inject(NgZone);
  public locationService = inject(LocationService);
  public authService = inject(AuthService);
  private refreshSubscription?: Subscription;
  private liveVolunteerSubscription?: Subscription;
  private wsSubscription?: Subscription;
  private map: any;
  private markers: any[] = [];
  private liveVolunteerMarkers: Map<string, any> = new Map();
  private infoWindow: any;

  // Expose Math to template
  Math = Math;

  users: MapUser[] = [];
  requests: MapRequest[] = [];
  liveVolunteers: VolunteerLocation[] = [];
  loading = true;
  error = '';
  lastUpdated = new Date();
  selectedItem: any = null;
  filterParish = '';
  showVolunteersOnly = false;
  showRequestsOnly = false;
  showLiveVolunteers = true;
  mapLoaded = false;
  
  // Location tracking
  isVolunteer = false;
  isTrackingLocation = false;
  locationError = '';

  // Jamaica center coordinates
  jamaicaCenter = { lat: 18.1096, lng: -77.2975 };

  // Parish coordinates for markers
  parishes = [
    { id: 'kingston', name: 'Kingston', lat: 17.9714, lng: -76.7920 },
    { id: 'st_andrew', name: 'St. Andrew', lat: 18.0179, lng: -76.7900 },
    { id: 'st_thomas', name: 'St. Thomas', lat: 17.9300, lng: -76.3500 },
    { id: 'portland', name: 'Portland', lat: 18.1750, lng: -76.4500 },
    { id: 'st_mary', name: 'St. Mary', lat: 18.3667, lng: -76.9167 },
    { id: 'st_ann', name: 'St. Ann', lat: 18.4167, lng: -77.2000 },
    { id: 'trelawny', name: 'Trelawny', lat: 18.3500, lng: -77.6000 },
    { id: 'st_james', name: 'St. James', lat: 18.4667, lng: -77.9167 },
    { id: 'hanover', name: 'Hanover', lat: 18.4000, lng: -78.1333 },
    { id: 'westmoreland', name: 'Westmoreland', lat: 18.2833, lng: -78.1500 },
    { id: 'st_elizabeth', name: 'St. Elizabeth', lat: 18.0667, lng: -77.8333 },
    { id: 'manchester', name: 'Manchester', lat: 18.0333, lng: -77.5000 },
    { id: 'clarendon', name: 'Clarendon', lat: 17.9500, lng: -77.2333 },
    { id: 'st_catherine', name: 'St. Catherine', lat: 18.0333, lng: -77.0500 }
  ];

  ngOnInit() {
    // Check if user is a volunteer or admin
    const user = this.authService.user;
    this.isVolunteer = user?.role === 'volunteer' || user?.role === 'admin';
    console.log('User role:', user?.role, 'isVolunteer:', this.isVolunteer);
    
    // Subscribe to tracking status
    this.locationService.isTracking$.subscribe(isTracking => {
      this.isTrackingLocation = isTracking;
      this.cdr.detectChanges();
    });
    
    // Subscribe to live volunteers
    this.liveVolunteerSubscription = this.locationService.liveVolunteers$.subscribe(volunteers => {
      this.liveVolunteers = volunteers;
      if (this.mapLoaded) {
        this.updateLiveVolunteerMarkers();
      }
    });
    
    this.loadGoogleMapsScript();
    this.loadMapData();
    
    // Refresh map data every 30 seconds
    this.refreshSubscription = interval(30000).subscribe(() => {
      this.loadMapData();
    });
  }

  ngAfterViewInit() {
    // Map will be initialized after script loads
  }

  ngOnDestroy() {
    this.refreshSubscription?.unsubscribe();
    this.liveVolunteerSubscription?.unsubscribe();
    this.wsSubscription?.unsubscribe();
  }

  loadGoogleMapsScript() {
    // Check if Google Maps is already loaded
    if (typeof google !== 'undefined' && google.maps) {
      this.initializeMap();
      return;
    }

    // Load Google Maps script
    const script = document.createElement('script');
    script.src = `https://maps.googleapis.com/maps/api/js?key=${environment.googleMapsApiKey}&libraries=places`;
    script.async = true;
    script.defer = true;
    script.onload = () => {
      this.initializeMap();
    };
    script.onerror = () => {
      console.error('Failed to load Google Maps');
      this.error = 'Failed to load map';
    };
    document.head.appendChild(script);
  }

  initializeMap() {
    // Wait for view to be ready
    setTimeout(() => {
      if (!this.mapContainer?.nativeElement) {
        setTimeout(() => this.initializeMap(), 100);
        return;
      }

      this.map = new google.maps.Map(this.mapContainer.nativeElement, {
        center: this.jamaicaCenter,
        zoom: 9,
        mapTypeId: 'roadmap',
        styles: [
          {
            featureType: 'water',
            elementType: 'geometry',
            stylers: [{ color: '#4fc3f7' }]
          },
          {
            featureType: 'landscape',
            elementType: 'geometry',
            stylers: [{ color: '#c8e6c9' }]
          },
          {
            featureType: 'poi.park',
            elementType: 'geometry',
            stylers: [{ color: '#a5d6a7' }]
          }
        ],
        mapTypeControl: true,
        streetViewControl: false,
        fullscreenControl: true,
        zoomControl: true
      });

      this.infoWindow = new google.maps.InfoWindow();
      
      // Use NgZone to properly update Angular bindings
      this.ngZone.run(() => {
        this.mapLoaded = true;
        this.cdr.detectChanges();
      });
      
      // Add parish markers
      this.addParishMarkers();
      
      // Update markers with data
      this.updateMapMarkers();
    }, 100);
  }

  addParishMarkers() {
    this.parishes.forEach(parish => {
      const marker = new google.maps.Marker({
        position: { lat: parish.lat, lng: parish.lng },
        map: this.map,
        title: parish.name,
        icon: {
          path: google.maps.SymbolPath.CIRCLE,
          scale: 8,
          fillColor: '#009b3a',
          fillOpacity: 0.8,
          strokeColor: '#ffffff',
          strokeWeight: 2
        },
        label: {
          text: parish.name.replace('St. ', 'St.'),
          color: '#1a3409',
          fontSize: '11px',
          fontWeight: 'bold'
        }
      });

      marker.addListener('click', () => {
        this.infoWindow.setContent(`
          <div style="padding: 8px; min-width: 150px;">
            <h4 style="margin: 0 0 8px 0; color: #009b3a;">${parish.name}</h4>
            <p style="margin: 0; font-size: 12px;">Parish of Jamaica</p>
          </div>
        `);
        this.infoWindow.open(this.map, marker);
      });
    });
  }

  loadMapData() {
    this.http.get<any>(`${environment.apiUrl}/map/data`).subscribe({
      next: (data) => {
        this.users = data.users || [];
        this.requests = data.requests || [];
        this.liveVolunteers = data.live_volunteers || [];
        this.lastUpdated = new Date();
        this.loading = false;
        
        if (this.mapLoaded) {
          this.updateMapMarkers();
          this.updateLiveVolunteerMarkers();
        }
      },
      error: (err) => {
        this.error = 'Failed to load map data';
        this.loading = false;
      }
    });
  }

  updateMapMarkers() {
    if (!this.map || !google) return;

    // Clear existing dynamic markers (not parish markers)
    this.markers.forEach(m => m.setMap(null));
    this.markers = [];

    // Add user markers
    const filteredUsers = this.getFilteredUsers();
    filteredUsers.forEach(user => {
      if (user.latitude && user.longitude) {
        const marker = new google.maps.Marker({
          position: { lat: user.latitude, lng: user.longitude },
          map: this.map,
          title: user.name,
          icon: {
            url: user.role === 'volunteer' 
              ? 'https://maps.google.com/mapfiles/ms/icons/blue-dot.png'
              : 'https://maps.google.com/mapfiles/ms/icons/green-dot.png',
            scaledSize: new google.maps.Size(32, 32)
          }
        });

        marker.addListener('click', () => {
          this.selectItem(user, 'user');
          this.infoWindow.setContent(`
            <div style="padding: 8px; min-width: 180px;">
              <h4 style="margin: 0 0 8px 0; color: ${user.role === 'volunteer' ? '#1976d2' : '#388e3c'};">
                ${user.name} ${user.is_verified ? '✓' : ''}
              </h4>
              <p style="margin: 0; font-size: 12px; color: #666;">
                <strong>Role:</strong> ${user.role}<br>
                <strong>Parish:</strong> ${user.parish?.replace('_', ' ') || 'N/A'}
              </p>
            </div>
          `);
          this.infoWindow.open(this.map, marker);
        });

        this.markers.push(marker);
      }
    });

    // Add request markers
    if (!this.showVolunteersOnly) {
      const filteredRequests = this.getFilteredRequests();
      filteredRequests.forEach(request => {
        if (request.latitude && request.longitude) {
          const marker = new google.maps.Marker({
            position: { lat: request.latitude, lng: request.longitude },
            map: this.map,
            title: request.title,
            icon: {
              url: request.is_featured
                ? 'https://maps.google.com/mapfiles/ms/icons/yellow-dot.png'
                : 'https://maps.google.com/mapfiles/ms/icons/red-dot.png',
              scaledSize: new google.maps.Size(32, 32)
            }
          });

          marker.addListener('click', () => {
            this.selectItem(request, 'request');
            this.infoWindow.setContent(`
              <div style="padding: 8px; min-width: 200px;">
                <h4 style="margin: 0 0 8px 0; color: #d32f2f;">
                  ${request.is_featured ? '⭐ ' : ''}${request.title}
                </h4>
                <p style="margin: 0; font-size: 12px; color: #666;">
                  <strong>Status:</strong> ${request.status}<br>
                  <strong>Parish:</strong> ${request.parish?.replace('_', ' ') || 'N/A'}<br>
                  <strong>Posted by:</strong> ${request.user_name}
                </p>
              </div>
            `);
            this.infoWindow.open(this.map, marker);
          });

          this.markers.push(marker);
        }
      });
    }
  }

  getFilteredUsers(): MapUser[] {
    let filtered = this.users;
    if (this.filterParish) {
      filtered = filtered.filter(u => u.parish === this.filterParish);
    }
    if (this.showVolunteersOnly) {
      filtered = filtered.filter(u => u.role === 'volunteer');
    }
    return filtered;
  }

  getFilteredRequests(): MapRequest[] {
    let filtered = this.requests;
    if (this.filterParish) {
      filtered = filtered.filter(r => r.parish === this.filterParish);
    }
    return filtered;
  }

  onFilterChange() {
    this.updateMapMarkers();
    this.updateLiveVolunteerMarkers();
  }

  selectItem(item: any, type: 'user' | 'request') {
    this.selectedItem = { ...item, type };
  }

  closeDetail() {
    this.selectedItem = null;
    if (this.infoWindow) {
      this.infoWindow.close();
    }
  }

  getVolunteerCount(): number {
    return this.users.filter(u => u.role === 'volunteer').length;
  }

  getActiveRequestCount(): number {
    return this.requests.filter(r => r.status === 'pending' || r.status === 'accepted').length;
  }

  getLiveVolunteerCount(): number {
    return this.liveVolunteers.length;
  }

  centerOnJamaica() {
    if (this.map) {
      this.map.setCenter(this.jamaicaCenter);
      this.map.setZoom(9);
    }
  }

  // ============== Live Volunteer Location Methods ==============

  updateLiveVolunteerMarkers() {
    if (!this.map || !google || !this.showLiveVolunteers) return;

    // Remove markers for volunteers no longer active
    const currentIds = new Set(this.liveVolunteers.map(v => v.id));
    this.liveVolunteerMarkers.forEach((marker, id) => {
      if (!currentIds.has(id)) {
        marker.setMap(null);
        this.liveVolunteerMarkers.delete(id);
      }
    });

    // Update or create markers for live volunteers
    this.liveVolunteers.forEach(volunteer => {
      const existingMarker = this.liveVolunteerMarkers.get(volunteer.id);
      
      if (existingMarker) {
        // Update existing marker position
        existingMarker.setPosition({ lat: volunteer.latitude, lng: volunteer.longitude });
      } else {
        // Create new pulsing marker for live volunteer
        const marker = new google.maps.Marker({
          position: { lat: volunteer.latitude, lng: volunteer.longitude },
          map: this.map,
          title: `${volunteer.name} (Live)`,
          icon: {
            path: google.maps.SymbolPath.CIRCLE,
            scale: 12,
            fillColor: '#00c853',
            fillOpacity: 0.9,
            strokeColor: '#ffffff',
            strokeWeight: 3
          },
          animation: google.maps.Animation.BOUNCE,
          zIndex: 1000 // Ensure live markers are on top
        });

        // Stop bouncing after 2 seconds, keep it visible
        setTimeout(() => {
          marker.setAnimation(null);
        }, 2000);

        marker.addListener('click', () => {
          this.infoWindow.setContent(`
            <div style="padding: 10px; min-width: 200px;">
              <div style="display: flex; align-items: center; margin-bottom: 8px;">
                <div style="width: 12px; height: 12px; background: #00c853; border-radius: 50%; margin-right: 8px; animation: pulse 1.5s infinite;"></div>
                <strong style="color: #00c853;">LIVE</strong>
              </div>
              <h4 style="margin: 0 0 8px 0; color: #1976d2;">
                ${volunteer.name} ${volunteer.is_verified ? '✓' : ''}
              </h4>
              <p style="margin: 0; font-size: 12px; color: #666;">
                <strong>Status:</strong> Active & Sharing Location<br>
                ${volunteer.parish ? `<strong>Parish:</strong> ${volunteer.parish.replace('_', ' ')}<br>` : ''}
                ${volunteer.accuracy ? `<strong>Accuracy:</strong> ±${Math.round(volunteer.accuracy)}m<br>` : ''}
                <strong>Updated:</strong> ${this.formatTimeAgo(volunteer.last_updated)}
              </p>
            </div>
            <style>
              @keyframes pulse {
                0% { opacity: 1; transform: scale(1); }
                50% { opacity: 0.5; transform: scale(1.2); }
                100% { opacity: 1; transform: scale(1); }
              }
            </style>
          `);
          this.infoWindow.open(this.map, marker);
        });

        this.liveVolunteerMarkers.set(volunteer.id, marker);
      }
    });
  }

  formatTimeAgo(dateString?: string): string {
    if (!dateString) return 'Just now';
    
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);
    
    if (seconds < 60) return 'Just now';
    if (seconds < 120) return '1 minute ago';
    if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`;
    return `${Math.floor(seconds / 3600)} hours ago`;
  }

  toggleLocationSharing() {
    if (this.isTrackingLocation) {
      this.locationService.stopTracking();
      this.locationError = '';
    } else {
      this.locationService.startTracking()
        .then(() => {
          this.locationError = '';
          // Center map on user's location
          this.locationService.currentLocation$.subscribe(pos => {
            if (pos && this.map) {
              this.map.setCenter({
                lat: pos.coords.latitude,
                lng: pos.coords.longitude
              });
              this.map.setZoom(14);
            }
          });
        })
        .catch((error: any) => {
          this.ngZone.run(() => {
            if (error.code === 1) {
              this.locationError = 'Location permission denied. Please enable location access.';
            } else if (error.code === 2) {
              this.locationError = 'Unable to determine your location. Please try again.';
            } else if (error.code === 3) {
              this.locationError = 'Location request timed out. Please try again.';
            } else {
              this.locationError = 'Failed to get location. Please try again.';
            }
            this.cdr.detectChanges();
          });
        });
    }
  }

  toggleLiveVolunteersView() {
    this.showLiveVolunteers = !this.showLiveVolunteers;
    
    if (this.showLiveVolunteers) {
      this.updateLiveVolunteerMarkers();
    } else {
      // Hide all live volunteer markers
      this.liveVolunteerMarkers.forEach(marker => marker.setMap(null));
      this.liveVolunteerMarkers.clear();
    }
  }
}
