import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { PushNotificationService } from '../../../services/push-notification.service';

@Component({
  selector: 'app-push-notification-toggle',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="push-toggle-card" data-testid="push-notification-toggle">
      <div class="toggle-info">
        <i class="fas fa-bell text-primary me-2"></i>
        <div>
          <strong>Push Notifications</strong>
          <small class="d-block text-muted">Get alerts when volunteers respond or new requests are posted</small>
        </div>
      </div>
      <div class="toggle-action">
        <div class="form-check form-switch">
          <input 
            class="form-check-input" 
            type="checkbox" 
            id="pushToggle"
            [checked]="isSubscribed"
            [disabled]="isLoading"
            (change)="toggleNotifications()"
          >
          <label class="form-check-label" for="pushToggle">
            {{ isSubscribed ? 'Enabled' : 'Disabled' }}
          </label>
        </div>
      </div>
    </div>

    <div *ngIf="errorMessage" class="alert alert-warning mt-2 small">
      <i class="fas fa-exclamation-triangle me-1"></i>{{ errorMessage }}
    </div>

    <div *ngIf="successMessage" class="alert alert-success mt-2 small">
      <i class="fas fa-check-circle me-1"></i>{{ successMessage }}
    </div>
  `,
  styles: [`
    .push-toggle-card {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 1rem;
      background: #f8fafc;
      border-radius: 12px;
      border: 1px solid #e2e8f0;
    }

    .toggle-info {
      display: flex;
      align-items: flex-start;
      gap: 0.5rem;
    }

    .toggle-info i {
      font-size: 1.25rem;
      margin-top: 2px;
    }

    .toggle-info small {
      font-size: 0.75rem;
    }

    .form-check-input:checked {
      background-color: #10b981;
      border-color: #10b981;
    }

    .form-check-input {
      width: 3rem;
      height: 1.5rem;
      cursor: pointer;
    }

    .form-check-label {
      font-size: 0.85rem;
      margin-left: 0.5rem;
    }

    @media (max-width: 480px) {
      .push-toggle-card {
        flex-direction: column;
        gap: 1rem;
        text-align: center;
      }

      .toggle-info {
        flex-direction: column;
        align-items: center;
      }
    }
  `]
})
export class PushNotificationToggleComponent implements OnInit {
  isSubscribed = false;
  isLoading = false;
  errorMessage = '';
  successMessage = '';

  constructor(private pushService: PushNotificationService) {}

  ngOnInit(): void {
    this.pushService.subscriptionStatus.subscribe(status => {
      this.isSubscribed = status;
    });
  }

  async toggleNotifications(): Promise<void> {
    this.isLoading = true;
    this.errorMessage = '';
    this.successMessage = '';

    try {
      if (this.isSubscribed) {
        const success = await this.pushService.unsubscribe();
        if (success) {
          this.successMessage = 'Push notifications disabled';
        }
      } else {
        const success = await this.pushService.subscribe();
        if (success) {
          this.successMessage = 'Push notifications enabled! You\'ll receive alerts for new activity.';
        } else {
          this.errorMessage = 'Please allow notifications in your browser settings.';
        }
      }
    } catch (error) {
      this.errorMessage = 'Failed to update notification settings. Please try again.';
    } finally {
      this.isLoading = false;
      
      // Clear messages after 3 seconds
      setTimeout(() => {
        this.successMessage = '';
        this.errorMessage = '';
      }, 3000);
    }
  }
}
