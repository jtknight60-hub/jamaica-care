import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { GoogleMap, MapMarker } from '@angular/google-maps';
import { RouterModule } from '@angular/router';

import { AuthService } from '../../../services/auth.service';
import { LocationService } from '../../../services/location.service';
import { LiveLocation,SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';

@Component({
  standalone: true,
  imports: [CommonModule, RouterModule, GoogleMap, MapMarker],
  templateUrl: './user-dashboard.html',
  styleUrls: ['./user-dashboard.css'],
})
export class UserDashboardComponent implements OnInit {
  center: google.maps.LatLngLiteral = { lat: 18.0179, lng: -76.8099 };
  zoom = 14;
  geoError = '';
  private map: google.maps.Map | null = null;
  private infoWindow: google.maps.InfoWindow | null = null;

  nearbyVolunteers: Array<{ id: string; name: string; distance: number; latitude?: number; longitude?: number }> = [];
  volunteerLiveLocation: LiveLocation | null = null;

  constructor(
    private locationService: LocationService,
    private userService: UserService,
    private socketService: SocketService,
    private authService: AuthService,
  ) {}

  ngOnInit(): void {
    const userId = this.authService.user?.id || JSON.parse(localStorage.getItem('user') || '{}')?.id;
    if (userId) {
      this.socketService.joinRoom(userId);
    }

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
}
