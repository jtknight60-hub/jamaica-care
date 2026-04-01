import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { PushNotificationService } from '../../../services/push-notification.service';
import { ToastrService } from 'ngx-toastr';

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
          <small class="d-block text-muted">Get alerts when volunteers respond, new requests are posted, or you earn badges</small>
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
            data-testid="push-toggle-checkbox"
          >
          <label class="form-check-label" for="pushToggle">
            {{ isSubscribed ? 'Enabled' : 'Disabled' }}
          </label>
        </div>
      </div>
    </div>

    <div *ngIf="!isSupported" class="alert alert-warning mt-2 small">
      <i class="fas fa-exclamation-triangle me-1"></i>
      Push notifications are not supported in this browser.
    </div>

    <div *ngIf="permissionDenied" class="alert alert-warning mt-2 small">
      <i class="fas fa-exclamation-triangle me-1"></i>
      Notification permission was denied. Please enable it in your browser settings.
    </div>

    <div *ngIf="errorMessage" class="alert alert-danger mt-2 small">
      <i class="fas fa-times-circle me-1"></i>{{ errorMessage }}
    </div>

    <div *ngIf="successMessage" class="alert alert-success mt-2 small">
      <i class="fas fa-check-circle me-1"></i>{{ successMessage }}
    </div>

    <!-- Test Notification Button -->
    <div *ngIf="isSubscribed" class="test-notification-section mt-3">
      <button 
        class="btn btn-outline-primary btn-sm"
        [disabled]="isTestingNotification"
        (click)="sendTestNotification()"
        data-testid="test-notification-btn">
        <i class="fas" [ngClass]="isTestingNotification ? 'fa-spinner fa-spin' : 'fa-paper-plane'"></i>
        {{ isTestingNotification ? 'Sending...' : 'Send Test Notification' }}
      </button>
      <small class="d-block text-muted mt-1">
        Test if notifications are working correctly
      </small>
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
    
    .test-notification-section {
      padding: 0.75rem;
      background: rgba(0, 176, 155, 0.05);
      border-radius: 8px;
      border: 1px dashed rgba(0, 176, 155, 0.3);
    }
    
    .test-notification-section .btn {
      border-radius: 20px;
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
    
    /* Dark mode support */
    :host-context([data-theme="dark"]) .push-toggle-card,
    :host-context(.dark-theme) .push-toggle-card {
      background: rgba(255, 255, 255, 0.05);
      border-color: rgba(255, 255, 255, 0.1);
    }
    
    :host-context([data-theme="dark"]) .toggle-info strong,
    :host-context(.dark-theme) .toggle-info strong {
      color: #fff;
    }
    
    :host-context([data-theme="dark"]) .toggle-info small,
    :host-context(.dark-theme) .toggle-info small {
      color: #94a3b8;
    }
    
    :host-context([data-theme="dark"]) .form-check-label,
    :host-context(.dark-theme) .form-check-label {
      color: #94a3b8;
    }
    
    :host-context([data-theme="dark"]) .test-notification-section,
    :host-context(.dark-theme) .test-notification-section {
      background: rgba(0, 176, 155, 0.1);
    }
  `]
})
export class PushNotificationToggleComponent implements OnInit {
  private pushService = inject(PushNotificationService);
  private toastr = inject(ToastrService);
  
  isSubscribed = false;
  isSupported = true;
  isLoading = false;
  isTestingNotification = false;
  permissionDenied = false;
  errorMessage = '';
  successMessage = '';

  ngOnInit(): void {
    // Check support
    this.pushService.supported.subscribe(supported => {
      this.isSupported = supported;
    });
    
    // Check subscription status
    this.pushService.subscriptionStatus.subscribe(status => {
      this.isSubscribed = status;
    });
    
    // Check permission
    this.pushService.permission.subscribe(permission => {
      this.permissionDenied = permission === 'denied';
    });
    
    // Initialize the service
    this.pushService.initialize();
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
          this.toastr.info('Push notifications disabled');
        }
      } else {
        const success = await this.pushService.subscribe();
        if (success) {
          this.successMessage = 'Push notifications enabled! You\'ll receive alerts for new activity.';
          this.toastr.success('Push notifications enabled!');
        } else {
          this.errorMessage = 'Please allow notifications in your browser settings.';
          this.permissionDenied = true;
        }
      }
    } catch (error) {
      this.errorMessage = 'Failed to update notification settings. Please try again.';
      this.toastr.error('Failed to update settings');
    } finally {
      this.isLoading = false;
      
      // Clear messages after 5 seconds
      setTimeout(() => {
        this.successMessage = '';
        this.errorMessage = '';
      }, 5000);
    }
  }
  
  sendTestNotification(): void {
    this.isTestingNotification = true;
    
    this.pushService.sendTestNotification().subscribe({
      next: (response) => {
        if (response.success) {
          this.toastr.success('Test notification sent! Check your browser.');
        } else {
          this.toastr.warning(response.message || 'Could not send test notification');
        }
        this.isTestingNotification = false;
      },
      error: (error) => {
        this.toastr.error('Failed to send test notification');
        this.isTestingNotification = false;
      }
    });
  }
}
