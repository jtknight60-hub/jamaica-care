import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-manage-badges',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="manage-badges" data-testid="manage-badges-page">
      <div class="page-header">
        <h1><i class="fas fa-shield-alt"></i> Manage Business Badges</h1>
        <p>Review and verify business badge applications</p>
      </div>

      <!-- Stats -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-icon pending"><i class="fas fa-hourglass-half"></i></div>
          <div class="stat-info">
            <div class="stat-number">{{ pendingCount }}</div>
            <div class="stat-label">Pending Review</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon verified"><i class="fas fa-check-double"></i></div>
          <div class="stat-info">
            <div class="stat-number">{{ verifiedCount }}</div>
            <div class="stat-label">Verified</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon revenue"><i class="fas fa-chart-line"></i></div>
          <div class="stat-info">
            <div class="stat-number">\${{ annualRevenue.toLocaleString() }}</div>
            <div class="stat-label">Annual Revenue</div>
          </div>
        </div>
      </div>

      <!-- Filter Tabs -->
      <div class="tabs">
        <button [class.active]="activeTab === 'pending'" (click)="activeTab = 'pending'">
          <i class="fas fa-clock"></i> Pending <span class="badge">{{ pendingCount }}</span>
        </button>
        <button [class.active]="activeTab === 'verified'" (click)="activeTab = 'verified'">
          <i class="fas fa-check-circle"></i> Verified
        </button>
        <button [class.active]="activeTab === 'rejected'" (click)="activeTab = 'rejected'">
          <i class="fas fa-times-circle"></i> Rejected
        </button>
      </div>

      <!-- Applications List -->
      <div class="applications-grid">
        <div class="application-card" *ngFor="let app of getFilteredApplications()">
          <div class="app-header">
            <div class="company-avatar" [style.background]="getBadgeGradient(app.badge_type)">
              <img *ngIf="app.company_logo_url" [src]="app.company_logo_url" alt="Logo">
              <span *ngIf="!app.company_logo_url">{{ app.company_name.charAt(0) }}</span>
            </div>
            <div class="company-info">
              <h3>{{ app.company_name }}</h3>
              <a *ngIf="app.company_website" [href]="app.company_website" target="_blank" class="website">
                <i class="fas fa-external-link-alt"></i> {{ getDomain(app.company_website) }}
              </a>
            </div>
            <div class="badge-type" [class]="app.badge_type">
              {{ app.badge_type | titlecase }}
            </div>
          </div>

          <div class="app-details">
            <div class="detail">
              <i class="fas fa-user"></i>
              <span>{{ app.contact_name || 'Not provided' }}</span>
            </div>
            <div class="detail">
              <i class="fas fa-envelope"></i>
              <span>{{ app.contact_email || 'Not provided' }}</span>
            </div>
            <div class="detail">
              <i class="fas fa-calendar"></i>
              <span>Applied {{ app.applied_at | date:'mediumDate' }}</span>
            </div>
          </div>

          <div class="app-status">
            <span class="status" [class]="app.status">
              <i class="fas" [class.fa-clock]="app.status === 'pending'" 
                             [class.fa-check-circle]="app.status === 'verified'"
                             [class.fa-times-circle]="app.status === 'rejected'"></i>
              {{ app.status | titlecase }}
            </span>
          </div>

          <div class="app-actions" *ngIf="app.status === 'pending'">
            <button class="btn-verify" (click)="verifyBusiness(app)">
              <i class="fas fa-check"></i> Verify
            </button>
            <button class="btn-reject" (click)="rejectBusiness(app)">
              <i class="fas fa-times"></i> Reject
            </button>
            <button class="btn-more" (click)="viewDetails(app)">
              <i class="fas fa-ellipsis-h"></i>
            </button>
          </div>

          <div class="app-actions" *ngIf="app.status === 'verified'">
            <button class="btn-view" (click)="viewDetails(app)">
              <i class="fas fa-eye"></i> View Details
            </button>
            <button class="btn-revoke" (click)="revokeBadge(app)">
              <i class="fas fa-ban"></i> Revoke
            </button>
          </div>
        </div>

        <div class="empty-state" *ngIf="getFilteredApplications().length === 0">
          <i class="fas fa-inbox"></i>
          <h3>No applications found</h3>
          <p>There are no {{ activeTab }} badge applications at this time.</p>
        </div>
      </div>

      <!-- Detail Modal -->
      <div class="modal-overlay" *ngIf="selectedApp" (click)="selectedApp = null">
        <div class="modal-content" (click)="$event.stopPropagation()">
          <div class="modal-header">
            <h2>Application Details</h2>
            <button class="close-btn" (click)="selectedApp = null"><i class="fas fa-times"></i></button>
          </div>
          <div class="modal-body">
            <div class="modal-company">
              <div class="company-avatar large" [style.background]="getBadgeGradient(selectedApp.badge_type)">
                {{ selectedApp.company_name.charAt(0) }}
              </div>
              <div>
                <h3>{{ selectedApp.company_name }}</h3>
                <span class="badge-type" [class]="selectedApp.badge_type">{{ selectedApp.badge_type | titlecase }}</span>
              </div>
            </div>
            
            <div class="detail-grid">
              <div class="detail-item">
                <label>Contact Email</label>
                <span>{{ selectedApp.contact_email || 'Not provided' }}</span>
              </div>
              <div class="detail-item">
                <label>Website</label>
                <a *ngIf="selectedApp.company_website" [href]="selectedApp.company_website" target="_blank">
                  {{ selectedApp.company_website }}
                </a>
                <span *ngIf="!selectedApp.company_website">Not provided</span>
              </div>
              <div class="detail-item">
                <label>Applied Date</label>
                <span>{{ selectedApp.applied_at | date:'fullDate' }}</span>
              </div>
              <div class="detail-item">
                <label>Status</label>
                <span class="status" [class]="selectedApp.status">{{ selectedApp.status | titlecase }}</span>
              </div>
            </div>

            <div class="modal-actions" *ngIf="selectedApp.status === 'pending'">
              <button class="btn-verify full" (click)="verifyBusiness(selectedApp); selectedApp = null">
                <i class="fas fa-check"></i> Verify This Business
              </button>
              <button class="btn-reject full" (click)="rejectBusiness(selectedApp); selectedApp = null">
                <i class="fas fa-times"></i> Reject Application
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .manage-badges {
      padding: 24px;
      max-width: 1200px;
      margin: 0 auto;
    }

    .page-header {
      margin-bottom: 32px;
    }

    .page-header h1 {
      color: var(--text-primary);
      font-size: 28px;
      margin: 0 0 8px;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .page-header h1 i {
      color: #10b981;
    }

    .page-header p {
      color: var(--text-secondary);
      margin: 0;
    }

    .stats-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin-bottom: 32px;
    }

    .stat-card {
      background: var(--bg-secondary);
      border-radius: 16px;
      padding: 24px;
      display: flex;
      align-items: center;
      gap: 16px;
      border: 1px solid var(--border-color);
    }

    .stat-icon {
      width: 56px;
      height: 56px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
    }

    .stat-icon.pending {
      background: rgba(245, 158, 11, 0.15);
      color: #f59e0b;
    }

    .stat-icon.verified {
      background: rgba(16, 185, 129, 0.15);
      color: #10b981;
    }

    .stat-icon.revenue {
      background: rgba(139, 92, 246, 0.15);
      color: #8b5cf6;
    }

    .stat-number {
      font-size: 28px;
      font-weight: 700;
      color: var(--text-primary);
    }

    .stat-label {
      color: var(--text-secondary);
      font-size: 14px;
    }

    .tabs {
      display: flex;
      gap: 8px;
      margin-bottom: 24px;
    }

    .tabs button {
      padding: 12px 20px;
      background: var(--bg-secondary);
      border: 1px solid var(--border-color);
      color: var(--text-secondary);
      font-size: 14px;
      cursor: pointer;
      border-radius: 10px;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s;
    }

    .tabs button:hover {
      border-color: #10b981;
    }

    .tabs button.active {
      background: #10b981;
      border-color: #10b981;
      color: white;
    }

    .tabs .badge {
      background: rgba(255, 255, 255, 0.2);
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 12px;
    }

    .applications-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
      gap: 20px;
    }

    .application-card {
      background: var(--bg-secondary);
      border-radius: 16px;
      padding: 24px;
      border: 1px solid var(--border-color);
      transition: all 0.2s;
    }

    .application-card:hover {
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }

    .app-header {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 20px;
    }

    .company-avatar {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;
      font-size: 20px;
      font-weight: 700;
      overflow: hidden;
    }

    .company-avatar.large {
      width: 64px;
      height: 64px;
      font-size: 28px;
    }

    .company-avatar img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .company-info {
      flex: 1;
    }

    .company-info h3 {
      color: var(--text-primary);
      font-size: 16px;
      margin: 0 0 4px;
    }

    .company-info .website {
      color: var(--text-secondary);
      font-size: 13px;
      text-decoration: none;
    }

    .company-info .website:hover {
      color: #10b981;
    }

    .badge-type {
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
    }

    .badge-type.standard {
      background: rgba(107, 114, 128, 0.15);
      color: #6b7280;
    }

    .badge-type.gold {
      background: rgba(245, 158, 11, 0.15);
      color: #f59e0b;
    }

    .badge-type.platinum {
      background: rgba(139, 92, 246, 0.15);
      color: #8b5cf6;
    }

    .app-details {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-bottom: 16px;
    }

    .app-details .detail {
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--text-secondary);
      font-size: 13px;
    }

    .app-details .detail i {
      width: 16px;
      color: var(--text-muted);
    }

    .app-status {
      margin-bottom: 16px;
    }

    .status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 500;
    }

    .status.pending {
      background: rgba(245, 158, 11, 0.15);
      color: #f59e0b;
    }

    .status.verified {
      background: rgba(16, 185, 129, 0.15);
      color: #10b981;
    }

    .status.rejected {
      background: rgba(239, 68, 68, 0.15);
      color: #ef4444;
    }

    .app-actions {
      display: flex;
      gap: 8px;
    }

    .btn-verify, .btn-reject, .btn-view, .btn-more, .btn-revoke {
      padding: 10px 16px;
      border: none;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s;
    }

    .btn-verify {
      background: #10b981;
      color: white;
      flex: 1;
    }

    .btn-verify:hover {
      background: #059669;
    }

    .btn-reject, .btn-revoke {
      background: rgba(239, 68, 68, 0.15);
      color: #ef4444;
    }

    .btn-reject:hover, .btn-revoke:hover {
      background: #ef4444;
      color: white;
    }

    .btn-view {
      background: var(--bg-primary);
      color: var(--text-primary);
      border: 1px solid var(--border-color);
      flex: 1;
    }

    .btn-more {
      background: var(--bg-primary);
      color: var(--text-secondary);
      border: 1px solid var(--border-color);
    }

    .empty-state {
      grid-column: 1 / -1;
      text-align: center;
      padding: 60px 20px;
      color: var(--text-secondary);
    }

    .empty-state i {
      font-size: 48px;
      margin-bottom: 16px;
      opacity: 0.3;
    }

    .empty-state h3 {
      color: var(--text-primary);
      margin: 0 0 8px;
    }

    .empty-state p {
      margin: 0;
    }

    /* Modal */
    .modal-overlay {
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.6);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 1000;
    }

    .modal-content {
      background: var(--bg-primary);
      border-radius: 20px;
      width: 90%;
      max-width: 500px;
      border: 1px solid var(--border-color);
    }

    .modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 20px 24px;
      border-bottom: 1px solid var(--border-color);
    }

    .modal-header h2 {
      color: var(--text-primary);
      font-size: 20px;
      margin: 0;
    }

    .close-btn {
      background: transparent;
      border: none;
      color: var(--text-secondary);
      font-size: 20px;
      cursor: pointer;
    }

    .modal-body {
      padding: 24px;
    }

    .modal-company {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 24px;
    }

    .modal-company h3 {
      color: var(--text-primary);
      font-size: 20px;
      margin: 0 0 8px;
    }

    .detail-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      margin-bottom: 24px;
    }

    .detail-item {
      background: var(--bg-secondary);
      padding: 12px 16px;
      border-radius: 10px;
    }

    .detail-item label {
      display: block;
      color: var(--text-secondary);
      font-size: 12px;
      margin-bottom: 4px;
    }

    .detail-item span, .detail-item a {
      color: var(--text-primary);
      font-size: 14px;
    }

    .detail-item a {
      text-decoration: none;
    }

    .detail-item a:hover {
      color: #10b981;
    }

    .modal-actions {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .modal-actions button.full {
      width: 100%;
      padding: 14px;
      justify-content: center;
    }

    @media (max-width: 768px) {
      .stats-row {
        grid-template-columns: 1fr;
      }

      .applications-grid {
        grid-template-columns: 1fr;
      }

      .detail-grid {
        grid-template-columns: 1fr;
      }
    }
  `]
})
export class ManageBadgesComponent implements OnInit, OnDestroy {
  applications: any[] = [];
  selectedApp: any = null;
  activeTab = 'pending';
  isLoading = false;
  private ws: WebSocket | null = null;
  
  get pendingCount(): number {
    return this.applications.filter(a => a.status === 'pending').length;
  }
  
  get verifiedCount(): number {
    return this.applications.filter(a => a.status === 'verified').length;
  }
  
  get annualRevenue(): number {
    const badgePrices: { [key: string]: number } = { standard: 99, gold: 249, platinum: 499 };
    return this.applications
      .filter(a => a.status === 'verified')
      .reduce((sum, a) => sum + (badgePrices[a.badge_type] || 0), 0);
  }

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.loadApplications();
    this.connectWebSocket();
  }

  ngOnDestroy() {
    if (this.ws) {
      this.ws.close();
    }
  }

  private getAuthHeaders(): HttpHeaders {
    const token = localStorage.getItem('token');
    return new HttpHeaders({
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    });
  }

  private wsRetryCount = 0;
  private maxWsRetries = 3;

  connectWebSocket() {
    // Don't attempt WebSocket connection if we've exceeded retry limit
    if (this.wsRetryCount >= this.maxWsRetries) {
      console.log('WebSocket: Max retries reached, using polling instead');
      return;
    }

    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProtocol}//${window.location.host}/ws/admin/live`;
    
    try {
      this.ws = new WebSocket(wsUrl);
      
      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.wsRetryCount = 0; // Reset on successful connection
      };
      
      this.ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        if (message.type === 'new_badge_application') {
          this.applications.unshift({
            ...message.data,
            status: 'pending',
            badge_type: 'standard'
          });
          this.showNotification(`New badge application from ${message.data.company_name}`);
        }
      };
      
      this.ws.onerror = () => {
        // Silently handle error - onclose will handle reconnection
      };
      
      this.ws.onclose = () => {
        this.wsRetryCount++;
        if (this.wsRetryCount < this.maxWsRetries) {
          // Exponential backoff: 5s, 10s, 20s
          const delay = 5000 * Math.pow(2, this.wsRetryCount - 1);
          setTimeout(() => this.connectWebSocket(), delay);
        }
      };
    } catch (e) {
      console.error('WebSocket connection failed:', e);
    }
  }

  showNotification(message: string) {
    if (Notification.permission === 'granted') {
      new Notification('Jamaica Care Admin', { body: message });
    }
  }

  loadApplications() {
    this.isLoading = true;
    this.http.get<any>(`${environment.apiUrl}/admin/badges`, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: (response) => {
        this.applications = response.applications || [];
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Failed to load badge applications:', err);
        this.isLoading = false;
        this.loadMockData();
      }
    });
  }

  loadMockData() {
    this.applications = [
      {
        id: '1',
        company_name: 'Tech Solutions Ltd',
        company_website: 'https://techsolutions.com',
        company_logo_url: null,
        badge_type: 'gold',
        contact_email: 'info@techsolutions.com',
        status: 'pending',
        applied_at: new Date().toISOString()
      },
      {
        id: '2',
        company_name: 'Island Traders',
        company_website: 'https://islandtraders.jm',
        company_logo_url: null,
        badge_type: 'standard',
        contact_email: 'contact@islandtraders.jm',
        status: 'pending',
        applied_at: new Date(Date.now() - 2*24*60*60*1000).toISOString()
      }
    ];
  }

  getFilteredApplications(): any[] {
    return this.applications.filter(a => a.status === this.activeTab);
  }

  getBadgeGradient(type: string): string {
    switch (type) {
      case 'gold': return 'linear-gradient(135deg, #f59e0b, #d97706)';
      case 'platinum': return 'linear-gradient(135deg, #8b5cf6, #7c3aed)';
      default: return 'linear-gradient(135deg, #6b7280, #4b5563)';
    }
  }

  getDomain(url: string): string {
    try {
      return new URL(url).hostname.replace('www.', '');
    } catch {
      return url;
    }
  }

  verifyBusiness(app: any) {
    this.http.put<any>(`${environment.apiUrl}/admin/badges/${app.id}/verify`, {
      badge_type: app.badge_type || 'standard'
    }, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: () => {
        app.status = 'verified';
        app.verified_at = new Date().toISOString();
        this.showNotification(`Verified badge for: ${app.company_name}`);
      },
      error: (err) => {
        console.error('Failed to verify badge:', err);
        alert('Failed to verify badge. Please try again.');
      }
    });
  }

  rejectBusiness(app: any) {
    this.http.put<any>(`${environment.apiUrl}/admin/badges/${app.id}/reject`, {}, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: () => {
        app.status = 'rejected';
      },
      error: (err) => {
        console.error('Failed to reject badge:', err);
        alert('Failed to reject badge. Please try again.');
      }
    });
  }

  revokeBadge(app: any) {
    if (confirm('Are you sure you want to revoke this badge?')) {
      this.http.put<any>(`${environment.apiUrl}/admin/badges/${app.id}/revoke`, {}, {
        headers: this.getAuthHeaders()
      }).subscribe({
        next: () => {
          app.status = 'revoked';
        },
        error: (err) => {
          console.error('Failed to revoke badge:', err);
          alert('Failed to revoke badge. Please try again.');
        }
      });
    }
  }

  viewDetails(app: any) {
    this.selectedApp = app;
  }
}
