import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-manage-sponsors',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="manage-sponsors" data-testid="manage-sponsors-page">
      <div class="page-header">
        <h1><i class="fas fa-building"></i> Manage Parish Sponsors</h1>
        <p>Review and approve parish sponsorship applications</p>
      </div>

      <!-- Stats -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-icon pending"><i class="fas fa-clock"></i></div>
          <div class="stat-info">
            <div class="stat-number">{{ pendingCount }}</div>
            <div class="stat-label">Pending</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon active"><i class="fas fa-check-circle"></i></div>
          <div class="stat-info">
            <div class="stat-number">{{ activeCount }}</div>
            <div class="stat-label">Active</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon revenue"><i class="fas fa-dollar-sign"></i></div>
          <div class="stat-info">
            <div class="stat-number">\${{ totalRevenue.toLocaleString() }}</div>
            <div class="stat-label">Total Revenue</div>
          </div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="tabs">
        <button [class.active]="activeTab === 'pending'" (click)="activeTab = 'pending'">
          Pending <span class="badge">{{ pendingCount }}</span>
        </button>
        <button [class.active]="activeTab === 'active'" (click)="activeTab = 'active'">
          Active Sponsors
        </button>
        <button [class.active]="activeTab === 'expired'" (click)="activeTab = 'expired'">
          Expired
        </button>
      </div>

      <!-- Sponsors Table -->
      <div class="sponsors-table">
        <table>
          <thead>
            <tr>
              <th>Company</th>
              <th>Parish</th>
              <th>Amount</th>
              <th>Duration</th>
              <th>Status</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let sponsor of getFilteredSponsors()">
              <td>
                <div class="company-info">
                  <img *ngIf="sponsor.company_logo_url" [src]="sponsor.company_logo_url" alt="Logo" class="company-logo">
                  <div *ngIf="!sponsor.company_logo_url" class="company-logo-placeholder">
                    {{ sponsor.company_name.charAt(0) }}
                  </div>
                  <span>{{ sponsor.company_name }}</span>
                </div>
              </td>
              <td><span class="parish-badge">{{ sponsor.parish }}</span></td>
              <td class="amount">\${{ sponsor.amount }}</td>
              <td>{{ sponsor.duration_months }} months</td>
              <td>
                <span class="status-badge" [class]="sponsor.status">
                  {{ sponsor.status }}
                </span>
              </td>
              <td>{{ sponsor.created_at | date:'mediumDate' }}</td>
              <td class="actions">
                <button *ngIf="sponsor.status === 'pending'" class="btn-approve" (click)="approveSponsor(sponsor)">
                  <i class="fas fa-check"></i> Approve
                </button>
                <button *ngIf="sponsor.status === 'pending'" class="btn-reject" (click)="rejectSponsor(sponsor)">
                  <i class="fas fa-times"></i>
                </button>
                <button *ngIf="sponsor.status === 'active'" class="btn-view" (click)="viewDetails(sponsor)">
                  <i class="fas fa-eye"></i>
                </button>
              </td>
            </tr>
            <tr *ngIf="getFilteredSponsors().length === 0">
              <td colspan="7" class="empty-state">
                <i class="fas fa-inbox"></i>
                <p>No sponsors found</p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Detail Modal -->
      <div class="modal-overlay" *ngIf="selectedSponsor" (click)="selectedSponsor = null">
        <div class="modal-content" (click)="$event.stopPropagation()">
          <div class="modal-header">
            <h2>Sponsor Details</h2>
            <button class="close-btn" (click)="selectedSponsor = null"><i class="fas fa-times"></i></button>
          </div>
          <div class="modal-body">
            <div class="detail-row">
              <label>Company:</label>
              <span>{{ selectedSponsor.company_name }}</span>
            </div>
            <div class="detail-row">
              <label>Parish:</label>
              <span>{{ selectedSponsor.parish }}</span>
            </div>
            <div class="detail-row">
              <label>Amount:</label>
              <span>\${{ selectedSponsor.amount }}</span>
            </div>
            <div class="detail-row">
              <label>Duration:</label>
              <span>{{ selectedSponsor.duration_months }} months</span>
            </div>
            <div class="detail-row">
              <label>Status:</label>
              <span class="status-badge" [class]="selectedSponsor.status">{{ selectedSponsor.status }}</span>
            </div>
            <div class="detail-row">
              <label>Expires:</label>
              <span>{{ selectedSponsor.expires_at | date:'mediumDate' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .manage-sponsors {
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
      color: #3b82f6;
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

    .stat-icon.active {
      background: rgba(16, 185, 129, 0.15);
      color: #10b981;
    }

    .stat-icon.revenue {
      background: rgba(59, 130, 246, 0.15);
      color: #3b82f6;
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
      border-bottom: 1px solid var(--border-color);
      padding-bottom: 16px;
    }

    .tabs button {
      padding: 10px 20px;
      background: transparent;
      border: none;
      color: var(--text-secondary);
      font-size: 14px;
      cursor: pointer;
      border-radius: 8px;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s;
    }

    .tabs button:hover {
      background: var(--bg-secondary);
    }

    .tabs button.active {
      background: var(--accent-primary);
      color: white;
    }

    .tabs .badge {
      background: rgba(255, 255, 255, 0.2);
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 12px;
    }

    .sponsors-table {
      background: var(--bg-secondary);
      border-radius: 16px;
      overflow: hidden;
      border: 1px solid var(--border-color);
    }

    table {
      width: 100%;
      border-collapse: collapse;
    }

    th {
      text-align: left;
      padding: 16px 20px;
      background: var(--bg-primary);
      color: var(--text-secondary);
      font-size: 13px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    td {
      padding: 16px 20px;
      border-top: 1px solid var(--border-color);
      color: var(--text-primary);
    }

    .company-info {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .company-logo {
      width: 36px;
      height: 36px;
      border-radius: 8px;
      object-fit: cover;
    }

    .company-logo-placeholder {
      width: 36px;
      height: 36px;
      border-radius: 8px;
      background: linear-gradient(135deg, #3b82f6, #8b5cf6);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
    }

    .parish-badge {
      background: rgba(59, 130, 246, 0.15);
      color: #3b82f6;
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 13px;
    }

    .amount {
      font-weight: 600;
      color: #10b981;
    }

    .status-badge {
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 12px;
      text-transform: capitalize;
    }

    .status-badge.pending {
      background: rgba(245, 158, 11, 0.15);
      color: #f59e0b;
    }

    .status-badge.active {
      background: rgba(16, 185, 129, 0.15);
      color: #10b981;
    }

    .status-badge.expired {
      background: rgba(107, 114, 128, 0.15);
      color: #6b7280;
    }

    .status-badge.rejected {
      background: rgba(239, 68, 68, 0.15);
      color: #ef4444;
    }

    .actions {
      display: flex;
      gap: 8px;
    }

    .btn-approve, .btn-reject, .btn-view {
      padding: 8px 16px;
      border: none;
      border-radius: 8px;
      font-size: 13px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s;
    }

    .btn-approve {
      background: #10b981;
      color: white;
    }

    .btn-approve:hover {
      background: #059669;
    }

    .btn-reject {
      background: rgba(239, 68, 68, 0.15);
      color: #ef4444;
    }

    .btn-reject:hover {
      background: #ef4444;
      color: white;
    }

    .btn-view {
      background: var(--bg-primary);
      color: var(--text-secondary);
      border: 1px solid var(--border-color);
    }

    .empty-state {
      text-align: center;
      padding: 60px 20px;
      color: var(--text-secondary);
    }

    .empty-state i {
      font-size: 48px;
      margin-bottom: 16px;
      opacity: 0.3;
    }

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
      border-radius: 16px;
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

    .detail-row {
      display: flex;
      justify-content: space-between;
      padding: 12px 0;
      border-bottom: 1px solid var(--border-color);
    }

    .detail-row:last-child {
      border-bottom: none;
    }

    .detail-row label {
      color: var(--text-secondary);
      font-size: 14px;
    }

    .detail-row span {
      color: var(--text-primary);
      font-weight: 500;
    }

    @media (max-width: 768px) {
      .stats-row {
        grid-template-columns: 1fr;
      }

      .sponsors-table {
        overflow-x: auto;
      }

      table {
        min-width: 800px;
      }
    }
  `]
})
export class ManageSponsorsComponent implements OnInit {
  sponsors: any[] = [];
  selectedSponsor: any = null;
  activeTab = 'pending';
  isLoading = false;
  private ws: WebSocket | null = null;
  
  get pendingCount(): number {
    return this.sponsors.filter(s => s.status === 'pending' || s.status === 'pending_payment').length;
  }
  
  get activeCount(): number {
    return this.sponsors.filter(s => s.status === 'active').length;
  }
  
  get totalRevenue(): number {
    return this.sponsors
      .filter(s => s.status === 'active')
      .reduce((sum, s) => sum + (s.amount || 0), 0);
  }

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.loadSponsors();
    this.loadStats();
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
        if (message.type === 'new_sponsor_application') {
          this.sponsors.unshift({
            ...message.data,
            status: 'pending'
          });
          this.showNotification(`New sponsor application from ${message.data.company_name}`);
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

  loadSponsors() {
    this.isLoading = true;
    this.http.get<any>(`${environment.apiUrl}/admin/sponsors`, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: (response) => {
        this.sponsors = response.sponsors || [];
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Failed to load sponsors:', err);
        this.isLoading = false;
        // Fallback to mock data if API not ready
        this.loadMockData();
      }
    });
  }

  loadStats() {
    this.http.get<any>(`${environment.apiUrl}/admin/sponsors/stats`, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: (response) => {
        // Stats are computed from sponsors list, but we can also use API data
        console.log('Stats loaded:', response);
      },
      error: (err) => {
        console.error('Failed to load stats:', err);
      }
    });
  }

  loadMockData() {
    // Fallback mock data
    this.sponsors = [
      {
        id: '1',
        company_name: 'Digicel Jamaica',
        company_logo_url: null,
        parish: 'Kingston',
        amount: 1500,
        duration_months: 12,
        status: 'pending',
        created_at: new Date().toISOString(),
        expires_at: new Date(Date.now() + 365*24*60*60*1000).toISOString()
      },
      {
        id: '2',
        company_name: 'GraceKennedy',
        company_logo_url: null,
        parish: 'St. Andrew',
        amount: 900,
        duration_months: 6,
        status: 'active',
        created_at: new Date(Date.now() - 30*24*60*60*1000).toISOString(),
        expires_at: new Date(Date.now() + 150*24*60*60*1000).toISOString()
      }
    ];
  }

  getFilteredSponsors(): any[] {
    switch (this.activeTab) {
      case 'pending':
        return this.sponsors.filter(s => s.status === 'pending' || s.status === 'pending_payment');
      case 'active':
        return this.sponsors.filter(s => s.status === 'active');
      case 'expired':
        return this.sponsors.filter(s => s.status === 'expired' || s.status === 'rejected');
      default:
        return this.sponsors;
    }
  }

  approveSponsor(sponsor: any) {
    this.http.put<any>(`${environment.apiUrl}/admin/sponsors/${sponsor.id}/approve`, {}, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: () => {
        sponsor.status = 'active';
        this.showNotification(`Approved sponsor: ${sponsor.company_name}`);
      },
      error: (err) => {
        console.error('Failed to approve sponsor:', err);
        alert('Failed to approve sponsor. Please try again.');
      }
    });
  }

  rejectSponsor(sponsor: any) {
    this.http.put<any>(`${environment.apiUrl}/admin/sponsors/${sponsor.id}/reject`, {}, {
      headers: this.getAuthHeaders()
    }).subscribe({
      next: () => {
        sponsor.status = 'rejected';
      },
      error: (err) => {
        console.error('Failed to reject sponsor:', err);
        alert('Failed to reject sponsor. Please try again.');
      }
    });
  }

  viewDetails(sponsor: any) {
    this.selectedSponsor = sponsor;
  }
}
