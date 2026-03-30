import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Router } from '@angular/router';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-sos',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="sos-container" data-testid="sos-page">
      <div class="sos-card">
        <div class="sos-header">
          <i class="fas fa-exclamation-triangle pulse"></i>
          <h1>Emergency SOS</h1>
          <p>Tap the button below to send an emergency alert to nearby volunteers</p>
        </div>

        <button 
          class="sos-button"
          [class.sending]="isSending"
          [class.sent]="isSent"
          [disabled]="isSending || isSent"
          (click)="sendSOS()"
          data-testid="sos-button">
          <span *ngIf="!isSending && !isSent">
            <i class="fas fa-phone-alt"></i>
            SEND SOS
          </span>
          <span *ngIf="isSending">
            <i class="fas fa-spinner fa-spin"></i>
            Sending...
          </span>
          <span *ngIf="isSent">
            <i class="fas fa-check"></i>
            Alert Sent!
          </span>
        </button>

        <div class="location-status" *ngIf="locationStatus">
          <i class="fas" [class.fa-map-marker-alt]="hasLocation" [class.fa-exclamation-circle]="!hasLocation"></i>
          {{ locationStatus }}
        </div>

        <div class="success-message" *ngIf="successMessage" data-testid="sos-success">
          <i class="fas fa-check-circle"></i>
          <p>{{ successMessage }}</p>
          <p class="volunteers-count" *ngIf="volunteersNotified">
            {{ volunteersNotified }} volunteers have been notified!
          </p>
        </div>

        <div class="error-message" *ngIf="errorMessage" data-testid="sos-error">
          <i class="fas fa-times-circle"></i>
          <p>{{ errorMessage }}</p>
        </div>

        <div class="sos-info">
          <h3>What happens when you press SOS?</h3>
          <ul>
            <li><i class="fas fa-bell"></i> All nearby volunteers receive an instant alert</li>
            <li><i class="fas fa-map-pin"></i> Your location is shared with responders</li>
            <li><i class="fas fa-star"></i> Your request is automatically featured</li>
            <li><i class="fas fa-clock"></i> Priority response within minutes</li>
          </ul>
        </div>

        <button class="back-button" (click)="goBack()">
          <i class="fas fa-arrow-left"></i> Back to Home
        </button>
      </div>
    </div>
  `,
  styles: [`
    .sos-container {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
      padding: 20px;
    }

    .sos-card {
      background: rgba(255, 255, 255, 0.05);
      backdrop-filter: blur(10px);
      border-radius: 24px;
      padding: 40px;
      max-width: 450px;
      width: 100%;
      text-align: center;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    .sos-header {
      margin-bottom: 30px;
    }

    .sos-header i {
      font-size: 48px;
      color: #ef4444;
      margin-bottom: 16px;
    }

    .sos-header i.pulse {
      animation: pulse 2s infinite;
    }

    @keyframes pulse {
      0%, 100% { transform: scale(1); opacity: 1; }
      50% { transform: scale(1.1); opacity: 0.8; }
    }

    .sos-header h1 {
      color: #fff;
      font-size: 28px;
      margin: 0 0 8px 0;
    }

    .sos-header p {
      color: rgba(255, 255, 255, 0.7);
      font-size: 14px;
      margin: 0;
    }

    .sos-button {
      width: 200px;
      height: 200px;
      border-radius: 50%;
      background: linear-gradient(145deg, #ef4444, #dc2626);
      border: none;
      color: white;
      font-size: 24px;
      font-weight: bold;
      cursor: pointer;
      box-shadow: 0 10px 40px rgba(239, 68, 68, 0.4);
      transition: all 0.3s ease;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      margin: 0 auto 24px;
    }

    .sos-button:hover:not(:disabled) {
      transform: scale(1.05);
      box-shadow: 0 15px 50px rgba(239, 68, 68, 0.5);
    }

    .sos-button:active:not(:disabled) {
      transform: scale(0.95);
    }

    .sos-button:disabled {
      cursor: not-allowed;
    }

    .sos-button.sending {
      background: linear-gradient(145deg, #f59e0b, #d97706);
      box-shadow: 0 10px 40px rgba(245, 158, 11, 0.4);
    }

    .sos-button.sent {
      background: linear-gradient(145deg, #10b981, #059669);
      box-shadow: 0 10px 40px rgba(16, 185, 129, 0.4);
    }

    .sos-button i {
      font-size: 48px;
      margin-bottom: 8px;
    }

    .location-status {
      color: rgba(255, 255, 255, 0.6);
      font-size: 13px;
      margin-bottom: 20px;
    }

    .location-status i {
      margin-right: 6px;
    }

    .success-message, .error-message {
      padding: 16px;
      border-radius: 12px;
      margin-bottom: 20px;
    }

    .success-message {
      background: rgba(16, 185, 129, 0.2);
      border: 1px solid rgba(16, 185, 129, 0.3);
      color: #10b981;
    }

    .error-message {
      background: rgba(239, 68, 68, 0.2);
      border: 1px solid rgba(239, 68, 68, 0.3);
      color: #ef4444;
    }

    .success-message i, .error-message i {
      font-size: 24px;
      margin-bottom: 8px;
    }

    .success-message p, .error-message p {
      margin: 0;
    }

    .volunteers-count {
      font-weight: bold;
      margin-top: 8px !important;
    }

    .sos-info {
      background: rgba(255, 255, 255, 0.05);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      text-align: left;
    }

    .sos-info h3 {
      color: #fff;
      font-size: 16px;
      margin: 0 0 12px 0;
    }

    .sos-info ul {
      list-style: none;
      padding: 0;
      margin: 0;
    }

    .sos-info li {
      color: rgba(255, 255, 255, 0.7);
      font-size: 14px;
      padding: 8px 0;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .sos-info li i {
      color: #10b981;
      width: 20px;
    }

    .back-button {
      background: transparent;
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: rgba(255, 255, 255, 0.7);
      padding: 12px 24px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    .back-button:hover {
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }

    .back-button i {
      margin-right: 8px;
    }
  `]
})
export class SosComponent implements OnInit {
  isSending = false;
  isSent = false;
  successMessage = '';
  errorMessage = '';
  locationStatus = '';
  hasLocation = false;
  volunteersNotified = 0;

  private latitude?: number;
  private longitude?: number;
  private parish?: string;

  constructor(
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {
    this.getLocation();
  }

  getLocation() {
    this.locationStatus = 'Getting your location...';
    
    if ('geolocation' in navigator) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          this.latitude = position.coords.latitude;
          this.longitude = position.coords.longitude;
          this.hasLocation = true;
          this.locationStatus = `Location found: ${this.latitude.toFixed(4)}, ${this.longitude.toFixed(4)}`;
        },
        (error) => {
          this.hasLocation = false;
          this.locationStatus = 'Location unavailable - alert will still work';
        },
        { enableHighAccuracy: true, timeout: 10000 }
      );
    } else {
      this.locationStatus = 'Geolocation not supported';
    }
  }

  sendSOS() {
    const token = localStorage.getItem('token');
    if (!token) {
      this.router.navigate(['/auth/login']);
      return;
    }

    this.isSending = true;
    this.errorMessage = '';
    this.successMessage = '';

    const headers = new HttpHeaders().set('Authorization', `Bearer ${token}`);
    const body = {
      latitude: this.latitude,
      longitude: this.longitude,
      parish: this.parish,
      message: 'Emergency help needed immediately!'
    };

    this.http.post<any>(`${environment.apiUrl}/sos`, body, { headers }).subscribe({
      next: (response) => {
        this.isSending = false;
        this.isSent = true;
        this.successMessage = response.message || 'Emergency alert sent!';
        this.volunteersNotified = response.volunteers_notified || 0;
      },
      error: (error) => {
        this.isSending = false;
        this.errorMessage = error.error?.detail || 'Failed to send SOS. Please try again.';
      }
    });
  }

  goBack() {
    this.router.navigate(['/']);
  }
}
