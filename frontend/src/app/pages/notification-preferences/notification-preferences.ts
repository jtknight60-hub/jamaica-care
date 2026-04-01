import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { environment } from '../../environments/environment';
import { PushNotificationService } from '../../services/push-notification.service';

@Component({
  selector: 'app-notification-preferences',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  template: `
    <section class="page-shell">
      <div class="container" style="max-width: 600px;">
        <div class="panel">
          <div class="d-flex align-items-center mb-4">
            <a routerLink="/profile" class="btn btn-link text-muted p-0 me-3">
              <i class="fas fa-arrow-left"></i>
            </a>
            <h2 class="section-title mb-0">Notification Preferences</h2>
          </div>

          <p class="text-muted mb-4">Choose how you want to receive updates about your requests and volunteer activity.</p>

          <!-- Push Notifications -->
          <div class="notification-card mb-3">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-primary-subtle me-3">
                  <i class="fas fa-bell text-primary"></i>
                </div>
                <div>
                  <h6 class="mb-0">Push Notifications</h6>
                  <small class="text-muted">Receive alerts on your device</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [checked]="preferences.pushEnabled"
                  (change)="togglePush()"
                  [disabled]="savingPush"
                />
              </div>
            </div>
          </div>

          <!-- Email Notifications -->
          <div class="notification-card mb-3">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-success-subtle me-3">
                  <i class="fas fa-envelope text-success"></i>
                </div>
                <div>
                  <h6 class="mb-0">Email Notifications</h6>
                  <small class="text-muted">Get updates in your inbox</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [(ngModel)]="preferences.emailEnabled"
                  (change)="savePreferences()"
                />
              </div>
            </div>
          </div>

          <hr class="my-4">

          <h5 class="mb-3">Notification Types</h5>

          <!-- New Request Alerts -->
          <div class="notification-card mb-3">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-info-subtle me-3">
                  <i class="fas fa-hand-holding-heart text-info"></i>
                </div>
                <div>
                  <h6 class="mb-0">New Help Requests</h6>
                  <small class="text-muted">When someone in your parish needs help</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [(ngModel)]="preferences.newRequests"
                  (change)="savePreferences()"
                />
              </div>
            </div>
          </div>

          <!-- Volunteer Response -->
          <div class="notification-card mb-3">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-warning-subtle me-3">
                  <i class="fas fa-user-check text-warning"></i>
                </div>
                <div>
                  <h6 class="mb-0">Volunteer Responses</h6>
                  <small class="text-muted">When a volunteer accepts your request</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [(ngModel)]="preferences.volunteerResponses"
                  (change)="savePreferences()"
                />
              </div>
            </div>
          </div>

          <!-- Messages -->
          <div class="notification-card mb-3">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-secondary-subtle me-3">
                  <i class="fas fa-comments text-secondary"></i>
                </div>
                <div>
                  <h6 class="mb-0">Messages</h6>
                  <small class="text-muted">When you receive a new message</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [(ngModel)]="preferences.messages"
                  (change)="savePreferences()"
                />
              </div>
            </div>
          </div>

          <!-- Weekly Summary -->
          <div class="notification-card">
            <div class="d-flex align-items-center justify-content-between">
              <div class="d-flex align-items-center">
                <div class="icon-box bg-purple-subtle me-3">
                  <i class="fas fa-chart-bar text-purple"></i>
                </div>
                <div>
                  <h6 class="mb-0">Weekly Summary</h6>
                  <small class="text-muted">Get a weekly activity report</small>
                </div>
              </div>
              <div class="form-check form-switch">
                <input 
                  class="form-check-input" 
                  type="checkbox" 
                  [(ngModel)]="preferences.weeklySummary"
                  (change)="savePreferences()"
                />
              </div>
            </div>
          </div>

          <div *ngIf="saveSuccess" class="alert alert-success mt-4">
            <i class="fas fa-check-circle me-2"></i>Preferences saved successfully!
          </div>
        </div>
      </div>
    </section>
  `,
  styles: [`
    .panel {
      background: white;
      border-radius: 16px;
      padding: 2rem;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    
    .section-title {
      font-weight: 700;
      color: #1e293b;
    }

    .notification-card {
      background: #f8fafc;
      border-radius: 12px;
      padding: 1rem 1.25rem;
      border: 1px solid #e2e8f0;
    }

    .icon-box {
      width: 44px;
      height: 44px;
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.1rem;
    }

    .bg-primary-subtle { background: rgba(59, 130, 246, 0.1); }
    .bg-success-subtle { background: rgba(16, 185, 129, 0.1); }
    .bg-info-subtle { background: rgba(6, 182, 212, 0.1); }
    .bg-warning-subtle { background: rgba(245, 158, 11, 0.1); }
    .bg-secondary-subtle { background: rgba(107, 114, 128, 0.1); }
    .bg-purple-subtle { background: rgba(139, 92, 246, 0.1); }
    .text-purple { color: #8b5cf6; }

    .form-check-input {
      width: 3rem;
      height: 1.5rem;
      cursor: pointer;
    }

    .form-check-input:checked {
      background-color: #10b981;
      border-color: #10b981;
    }

    h6 {
      font-weight: 600;
      color: #1e293b;
    }
  `]
})
export class NotificationPreferencesComponent implements OnInit {
  preferences = {
    pushEnabled: false,
    emailEnabled: true,
    newRequests: true,
    volunteerResponses: true,
    messages: true,
    weeklySummary: false
  };

  savingPush = false;
  saveSuccess = false;
  pushSupported = true;

  constructor(
    private http: HttpClient,
    private toastr: ToastrService,
    private pushService: PushNotificationService
  ) {}

  ngOnInit() {
    this.loadPreferences();
    
    // Initialize push service
    this.pushService.initialize();
    
    // Check if push is supported
    this.pushService.supported.subscribe(supported => {
      this.pushSupported = supported;
    });
    
    // Subscribe to push status
    this.pushService.subscriptionStatus.subscribe(status => {
      this.preferences.pushEnabled = status;
    });
  }

  loadPreferences() {
    this.http.get<any>(`${environment.apiUrl}/users/notification-preferences`).subscribe({
      next: (data) => {
        if (data) {
          this.preferences = { ...this.preferences, ...data };
        }
      },
      error: () => {
        // Use defaults if API fails
      }
    });
  }

  async togglePush() {
    this.savingPush = true;
    
    if (this.preferences.pushEnabled) {
      const success = await this.pushService.unsubscribe();
      if (success) {
        this.preferences.pushEnabled = false;
        this.showSaveSuccess();
      }
    } else {
      const success = await this.pushService.subscribe();
      if (success) {
        this.preferences.pushEnabled = true;
        this.showSaveSuccess();
      } else {
        this.toastr.warning('Please allow notifications in your browser settings');
      }
    }
    
    this.savingPush = false;
  }

  savePreferences() {
    this.http.put(`${environment.apiUrl}/users/notification-preferences`, this.preferences).subscribe({
      next: () => {
        this.showSaveSuccess();
      },
      error: () => {
        this.toastr.error('Failed to save preferences');
      }
    });
  }

  showSaveSuccess() {
    this.saveSuccess = true;
    setTimeout(() => this.saveSuccess = false, 3000);
  }
}
