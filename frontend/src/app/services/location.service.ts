import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable, interval, Subscription } from 'rxjs';
import { environment } from '../environments/environment';

declare var google: any;

export interface VolunteerLocation {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  accuracy?: number;
  is_verified?: boolean;
  avatar_url?: string;
  parish?: string;
  last_updated?: string;
}

@Injectable({ providedIn: 'root' })
export class LocationService {
  private http = inject(HttpClient);
  private watchId: number | null = null;
  private updateSubscription: Subscription | null = null;
  
  private isTrackingSubject = new BehaviorSubject<boolean>(false);
  public isTracking$ = this.isTrackingSubject.asObservable();
  
  private currentLocationSubject = new BehaviorSubject<GeolocationPosition | null>(null);
  public currentLocation$ = this.currentLocationSubject.asObservable();
  
  private liveVolunteersSubject = new BehaviorSubject<VolunteerLocation[]>([]);
  public liveVolunteers$ = this.liveVolunteersSubject.asObservable();

  constructor() {
    // Check initial status on service creation
    this.checkLocationStatus();
  }

  /**
   * Legacy method for backward compatibility
   */
  getCurrentLocation(): Promise<google.maps.LatLngLiteral> {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject('Geolocation not supported');
        return;
      }

      navigator.geolocation.getCurrentPosition(
        (position) => {
          resolve({
            lat: position.coords.latitude,
            lng: position.coords.longitude
          });
        },
        (error) => reject(error),
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    });
  }

  /**
   * Legacy watch method
   */
  watchLocation(callback: (loc: google.maps.LatLngLiteral) => void): void {
    navigator.geolocation.watchPosition(
      (pos) => {
        callback({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude
        });
      },
      (error) => {
        console.error('Location watch error:', error);
      },
      {
        enableHighAccuracy: true,
        maximumAge: 0
      }
    );
  }

  /**
   * Check if location sharing is currently active
   */
  checkLocationStatus(): void {
    this.http.get<any>(`${environment.apiUrl}/volunteer/location/status`).subscribe({
      next: (response) => {
        this.isTrackingSubject.next(response.is_sharing);
      },
      error: () => {
        this.isTrackingSubject.next(false);
      }
    });
  }

  /**
   * Start sharing location (for volunteers)
   */
  startTracking(): Promise<boolean> {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject(new Error('Geolocation is not supported by this browser'));
        return;
      }

      // Request permission and start watching
      navigator.geolocation.getCurrentPosition(
        (position) => {
          // Send initial position
          this.sendLocationUpdate(position);
          this.currentLocationSubject.next(position);
          
          // Start watching position
          this.watchId = navigator.geolocation.watchPosition(
            (pos) => {
              this.currentLocationSubject.next(pos);
              this.sendLocationUpdate(pos);
            },
            (error) => {
              console.error('Geolocation error:', error);
            },
            {
              enableHighAccuracy: true,
              timeout: 10000,
              maximumAge: 30000
            }
          );

          // Also send updates every 30 seconds even if position hasn't changed
          this.updateSubscription = interval(30000).subscribe(() => {
            const currentPos = this.currentLocationSubject.value;
            if (currentPos) {
              this.sendLocationUpdate(currentPos);
            }
          });

          this.isTrackingSubject.next(true);
          
          // Toggle on server
          this.http.post(`${environment.apiUrl}/volunteer/location/toggle`, { is_active: true }).subscribe();
          
          resolve(true);
        },
        (error) => {
          console.error('Failed to get location:', error);
          reject(error);
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    });
  }

  /**
   * Stop sharing location
   */
  stopTracking(): void {
    if (this.watchId !== null) {
      navigator.geolocation.clearWatch(this.watchId);
      this.watchId = null;
    }

    if (this.updateSubscription) {
      this.updateSubscription.unsubscribe();
      this.updateSubscription = null;
    }

    this.isTrackingSubject.next(false);
    this.currentLocationSubject.next(null);

    // Toggle off on server
    this.http.post(`${environment.apiUrl}/volunteer/location/toggle`, { is_active: false }).subscribe();
  }

  /**
   * Send location update to server
   */
  private sendLocationUpdate(position: GeolocationPosition): void {
    const data = {
      latitude: position.coords.latitude,
      longitude: position.coords.longitude,
      accuracy: position.coords.accuracy
    };

    this.http.post(`${environment.apiUrl}/volunteer/location`, data).subscribe({
      next: () => {
        console.log('Location updated successfully');
      },
      error: (err) => {
        console.error('Failed to update location:', err);
      }
    });
  }

  /**
   * Get all live volunteer locations
   */
  getLiveVolunteers(): Observable<{ volunteers: VolunteerLocation[], count: number }> {
    return this.http.get<{ volunteers: VolunteerLocation[], count: number }>(
      `${environment.apiUrl}/map/live-volunteers`
    );
  }

  /**
   * Refresh live volunteers list
   */
  refreshLiveVolunteers(): void {
    this.getLiveVolunteers().subscribe({
      next: (response) => {
        this.liveVolunteersSubject.next(response.volunteers);
      },
      error: (err) => {
        console.error('Failed to get live volunteers:', err);
      }
    });
  }

  /**
   * Update live volunteers from WebSocket message
   */
  updateVolunteerLocation(data: VolunteerLocation): void {
    const current = this.liveVolunteersSubject.value;
    const index = current.findIndex(v => v.id === data.id);
    
    if (index >= 0) {
      current[index] = data;
    } else {
      current.push(data);
    }
    
    this.liveVolunteersSubject.next([...current]);
  }

  /**
   * Remove volunteer from live list
   */
  removeVolunteer(volunteerId: string): void {
    const current = this.liveVolunteersSubject.value;
    this.liveVolunteersSubject.next(current.filter(v => v.id !== volunteerId));
  }

  /**
   * Check if browser supports geolocation
   */
  isGeolocationSupported(): boolean {
    return 'geolocation' in navigator;
  }

  /**
   * Get current tracking status
   */
  get isTracking(): boolean {
    return this.isTrackingSubject.value;
  }
}
