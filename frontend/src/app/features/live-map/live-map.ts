import { Component, OnInit, OnDestroy, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { interval, Subscription } from 'rxjs';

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
export class LiveMapComponent implements OnInit, OnDestroy {
  private http = inject(HttpClient);
  private refreshSubscription?: Subscription;

  // Expose Math to template
  Math = Math;

  users: MapUser[] = [];
  requests: MapRequest[] = [];
  loading = true;
  error = '';
  lastUpdated = new Date();
  selectedItem: any = null;
  filterParish = '';
  showVolunteersOnly = false;
  showRequestsOnly = false;

  // Jamaica map bounds for new SVG (viewBox 0 0 1000 500)
  // Mapped to percentage positions within the SVG
  jamaicaBounds = {
    north: 18.53,
    south: 17.70,
    east: -76.18,
    west: -78.37
  };

  // Parish positions optimized for the new SVG map
  parishes = [
    { id: 'kingston', name: 'Kingston', lat: 17.9714, lng: -76.7920, x: 78, y: 58 },
    { id: 'st_andrew', name: 'St. Andrew', lat: 18.0179, lng: -76.7900, x: 75, y: 52 },
    { id: 'st_thomas', name: 'St. Thomas', lat: 17.9300, lng: -76.3500, x: 85, y: 55 },
    { id: 'portland', name: 'Portland', lat: 18.1750, lng: -76.4500, x: 82, y: 42 },
    { id: 'st_mary', name: 'St. Mary', lat: 18.3667, lng: -76.9167, x: 72, y: 38 },
    { id: 'st_ann', name: 'St. Ann', lat: 18.4167, lng: -77.2000, x: 58, y: 36 },
    { id: 'trelawny', name: 'Trelawny', lat: 18.3500, lng: -77.6000, x: 45, y: 38 },
    { id: 'st_james', name: 'St. James', lat: 18.4667, lng: -77.9167, x: 32, y: 42 },
    { id: 'hanover', name: 'Hanover', lat: 18.4000, lng: -78.1333, x: 22, y: 46 },
    { id: 'westmoreland', name: 'Westmoreland', lat: 18.2833, lng: -78.1500, x: 20, y: 55 },
    { id: 'st_elizabeth', name: 'St. Elizabeth', lat: 18.0667, lng: -77.8333, x: 32, y: 62 },
    { id: 'manchester', name: 'Manchester', lat: 18.0333, lng: -77.5000, x: 48, y: 58 },
    { id: 'clarendon', name: 'Clarendon', lat: 17.9500, lng: -77.2333, x: 58, y: 62 },
    { id: 'st_catherine', name: 'St. Catherine', lat: 18.0333, lng: -77.0500, x: 68, y: 58 }
  ];

  ngOnInit() {
    this.loadMapData();
    // Refresh every 30 seconds
    this.refreshSubscription = interval(30000).subscribe(() => {
      this.loadMapData();
    });
  }

  ngOnDestroy() {
    this.refreshSubscription?.unsubscribe();
  }

  loadMapData() {
    this.http.get<any>(`${environment.apiUrl}/map/data`).subscribe({
      next: (data) => {
        this.users = data.users || [];
        this.requests = data.requests || [];
        this.lastUpdated = new Date();
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Failed to load map data';
        this.loading = false;
      }
    });
  }

  getParishPosition(parishId: string): { x: number, y: number } {
    const parish = this.parishes.find(p => p.id === parishId);
    if (!parish) return { x: 50, y: 50 };
    
    // Use preset x, y positions for the custom SVG map
    return { x: parish.x, y: parish.y };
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

  selectItem(item: any, type: 'user' | 'request') {
    this.selectedItem = { ...item, type };
  }

  closeDetail() {
    this.selectedItem = null;
  }

  getVolunteerCount(): number {
    return this.users.filter(u => u.role === 'volunteer').length;
  }

  getActiveRequestCount(): number {
    return this.requests.filter(r => r.status === 'pending' || r.status === 'accepted').length;
  }
}
