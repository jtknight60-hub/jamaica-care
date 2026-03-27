import { Component, OnInit, OnDestroy, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { NotificationService, Notification } from '../../../services/notification.service';
import { AuthService } from '../../../services/auth.service';
import { environment } from '../../../environments/environment';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-notification-bell',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="notification-bell dropdown" *ngIf="isLoggedIn">
      <button 
        class="btn btn-link position-relative p-2" 
        type="button" 
        data-bs-toggle="dropdown" 
        aria-expanded="false"
        (click)="toggleDropdown()"
        data-testid="notification-bell">
        <i class="fas fa-bell" [class.text-warning]="unreadCount > 0"></i>
        <span 
          class="badge bg-danger rounded-pill position-absolute top-0 start-100 translate-middle"
          *ngIf="unreadCount > 0"
          data-testid="notification-count">
          {{ unreadCount > 9 ? '9+' : unreadCount }}
        </span>
      </button>
      
      <div class="dropdown-menu dropdown-menu-end notification-dropdown shadow-lg" data-testid="notification-dropdown">
        <div class="notification-header d-flex justify-content-between align-items-center px-3 py-2 border-bottom">
          <h6 class="mb-0">Notifications</h6>
          <button 
            class="btn btn-link btn-sm p-0 text-muted" 
            *ngIf="unreadCount > 0"
            (click)="markAllRead()">
            Mark all read
          </button>
        </div>
        
        <div class="notification-body" style="max-height: 450px; overflow-y: auto;">
          <div *ngIf="notifications.length === 0" class="text-center text-muted py-4">
            <i class="fas fa-bell-slash fa-2x mb-2"></i>
            <p class="mb-0">No notifications yet</p>
          </div>
          
          <div 
            *ngFor="let notif of notifications.slice(0, 10)" 
            class="notification-item"
            [class.unread]="!notif.read">
            
            <!-- Header row with icon, title, time -->
            <div class="notification-row d-flex gap-3 py-3 px-3">
              <div class="notification-icon">
                <i class="fas" [ngClass]="getIconClass(notif.type)"></i>
              </div>
              <div class="notification-content flex-grow-1">
                <p class="mb-1 fw-semibold">{{ notif.title }}</p>
                <p class="mb-1 small text-muted">{{ notif.message }}</p>
                
                <!-- Request details for offer/request notifications -->
                <div *ngIf="notif.request_details" class="request-preview mt-2 p-2 bg-light rounded">
                  <div class="d-flex justify-content-between align-items-start mb-1">
                    <span class="fw-medium small">{{ notif.request_details.title }}</span>
                    <span class="badge bg-warning text-dark small" *ngIf="notif.request_details.urgency">
                      {{ notif.request_details.urgency | titlecase }}
                    </span>
                  </div>
                  <p class="small text-muted mb-1" *ngIf="notif.request_details.description">
                    {{ notif.request_details.description | slice:0:80 }}{{ notif.request_details.description.length > 80 ? '...' : '' }}
                  </p>
                  <div class="d-flex gap-2 align-items-center small text-muted">
                    <span *ngIf="notif.request_details.parish">
                      <i class="fas fa-map-marker-alt me-1"></i>{{ notif.request_details.parish | titlecase }}
                    </span>
                    <span *ngIf="notif.request_details.category">
                      <i class="fas fa-tag me-1"></i>{{ notif.request_details.category | titlecase }}
                    </span>
                  </div>
                </div>
                
                <small class="text-muted">{{ getTimeAgo(notif.created_at) }}</small>
                
                <!-- Action buttons for volunteers on request notifications -->
                <div *ngIf="isVolunteer && notif.type === 'request' && notif.request_id && !notif.action_taken" class="mt-2 d-flex gap-2">
                  <button 
                    class="btn btn-sm btn-success"
                    (click)="acceptRequestFromNotification(notif); $event.stopPropagation()"
                    [disabled]="processingNotifId === notif.id"
                    data-testid="notif-accept-btn">
                    <i class="fas fa-hand-holding-heart me-1" *ngIf="processingNotifId !== notif.id"></i>
                    <i class="fas fa-spinner fa-spin me-1" *ngIf="processingNotifId === notif.id"></i>
                    Accept & Help
                  </button>
                  <button 
                    class="btn btn-sm btn-outline-secondary"
                    (click)="viewRequestDetails(notif); $event.stopPropagation()"
                    data-testid="notif-view-btn">
                    <i class="fas fa-eye me-1"></i>View
                  </button>
                </div>
                
                <!-- Action taken badge -->
                <div *ngIf="notif.action_taken" class="mt-2">
                  <span class="badge bg-success"><i class="fas fa-check me-1"></i>{{ notif.action_taken }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="notification-footer border-top px-3 py-2 text-center" *ngIf="notifications.length > 0">
          <a routerLink="/notifications" class="text-primary small">View all notifications</a>
        </div>
      </div>
    </div>
    
    <!-- Push Notification Permission Request -->
    <div class="push-permission-banner" *ngIf="showPermissionBanner && isLoggedIn">
      <div class="d-flex align-items-center gap-2">
        <i class="fas fa-bell text-warning"></i>
        <span>Enable notifications to stay updated</span>
        <button class="btn btn-sm btn-success" (click)="enablePushNotifications()">Enable</button>
        <button class="btn btn-sm btn-link text-muted" (click)="dismissPermissionBanner()">Later</button>
      </div>
    </div>
  `,
  styles: [`
    .notification-bell .btn-link {
      color: white;
      font-size: 1.1rem;
    }
    
    .notification-bell .btn-link:hover {
      color: #fbbf24;
    }
    
    .notification-dropdown {
      width: 400px;
      border-radius: 12px;
      border: none;
    }
    
    .notification-item {
      border-bottom: 1px solid #f1f5f9;
      transition: background-color 0.2s;
    }
    
    .notification-item:hover {
      background-color: #f8fafc;
    }
    
    .notification-item.unread {
      background-color: #eff6ff;
    }
    
    .notification-icon {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      background: #e2e8f0;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    
    .notification-icon i {
      color: #64748b;
    }
    
    .notification-item.unread .notification-icon {
      background: #dbeafe;
    }
    
    .notification-item.unread .notification-icon i {
      color: #3b82f6;
    }
    
    .request-preview {
      border-left: 3px solid #fbbf24;
    }
    
    .push-permission-banner {
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: white;
      padding: 1rem;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.15);
      z-index: 1000;
      animation: slideIn 0.3s ease;
    }
    
    @keyframes slideIn {
      from { transform: translateY(100%); opacity: 0; }
      to { transform: translateY(0); opacity: 1; }
    }
    
    @media (max-width: 576px) {
      .notification-dropdown {
        width: 320px;
      }
    }
  `]
})
export class NotificationBellComponent implements OnInit, OnDestroy {
  private notificationService = inject(NotificationService);
  private authService = inject(AuthService);
  private cdr = inject(ChangeDetectorRef);
  private router = inject(Router);
  private http = inject(HttpClient);
  
  notifications: Notification[] = [];
  unreadCount = 0;
  isLoggedIn: boolean;
  isVolunteer: boolean = false;
  showPermissionBanner = false;
  processingNotifId: string | null = null;
  
  private subscriptions: Subscription[] = [];

  constructor() {
    // Initialize isLoggedIn in constructor to avoid NG0100 error
    this.isLoggedIn = this.authService.isLoggedIn();
    const user = this.authService.getUser();
    this.isVolunteer = user?.role === 'volunteer' || user?.role === 'admin';
  }

  ngOnInit() {
    
    if (this.isLoggedIn) {
      // Load notifications
      this.notificationService.loadNotifications();
      
      // Subscribe to notifications
      this.subscriptions.push(
        this.notificationService.notifications$.subscribe(notifs => {
          this.notifications = notifs;
          this.cdr.detectChanges();
        }),
        this.notificationService.getUnreadCount().subscribe(count => {
          this.unreadCount = count;
          this.cdr.detectChanges();
        })
      );
      
      // Connect WebSocket
      const user = this.authService.getUser();
      if (user?.id) {
        this.notificationService.connectWebSocket(user.id);
      }
      
      // Check if should show permission banner
      this.checkPermissionBanner();
    }
  }

  ngOnDestroy() {
    this.subscriptions.forEach(sub => sub.unsubscribe());
    this.notificationService.disconnectWebSocket();
  }

  toggleDropdown() {
    // Reload notifications when dropdown is opened
    this.notificationService.loadNotifications();
  }

  markAsRead(notification: Notification) {
    if (!notification.read) {
      this.notificationService.markAsRead(notification.id).subscribe();
    }
  }

  markAllRead() {
    this.notificationService.markAllAsRead().subscribe(() => {
      this.notificationService.loadNotifications();
    });
  }

  acceptRequestFromNotification(notif: Notification): void {
    if (!notif.request_id) return;
    
    this.processingNotifId = notif.id;
    
    this.http.post(`${environment.apiUrl}/offers`, {
      request_id: notif.request_id,
      message: 'I would like to help with this request.'
    }).subscribe({
      next: () => {
        notif.action_taken = 'Accepted';
        this.markAsRead(notif);
        this.processingNotifId = null;
        this.cdr.detectChanges();
        
        // Navigate to volunteer dashboard
        this.router.navigate(['/volunteer-dashboard']);
      },
      error: (err) => {
        this.processingNotifId = null;
        if (err.status === 409) {
          notif.action_taken = 'Already offered';
        } else {
          alert('Failed to accept request. Please try again.');
        }
        this.cdr.detectChanges();
      }
    });
  }

  viewRequestDetails(notif: Notification): void {
    if (notif.request_id) {
      this.markAsRead(notif);
      this.router.navigate(['/request-details', notif.request_id]);
    }
  }

  getIconClass(type: string): string {
    switch (type) {
      case 'request': return 'fa-hands-helping text-primary';
      case 'offer': return 'fa-handshake text-success';
      case 'message': return 'fa-comment text-info';
      case 'volunteer': return 'fa-user-check text-warning';
      case 'system': return 'fa-cog text-secondary';
      default: return 'fa-bell';
    }
  }

  getTimeAgo(dateStr: string): string {
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);
    
    if (minutes < 1) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    if (days < 7) return `${days}d ago`;
    return date.toLocaleDateString();
  }

  checkPermissionBanner() {
    const dismissed = localStorage.getItem('push-permission-dismissed');
    if (!dismissed && this.notificationService.pushPermission === 'default') {
      setTimeout(() => {
        this.showPermissionBanner = true;
      }, 5000); // Show after 5 seconds
    }
  }

  async enablePushNotifications() {
    const granted = await this.notificationService.requestPushPermission();
    if (granted) {
      this.showPermissionBanner = false;
    }
  }

  dismissPermissionBanner() {
    this.showPermissionBanner = false;
    localStorage.setItem('push-permission-dismissed', 'true');
  }
}
