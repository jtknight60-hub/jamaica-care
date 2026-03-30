import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { RouterModule } from '@angular/router';
import { environment } from '../../environments/environment';

interface OverviewData {
  period: string;
  users: {
    total: number;
    new_in_period: number;
    total_volunteers: number;
    verified_volunteers: number;
    verification_rate: number;
  };
  requests: {
    total: number;
    completed: number;
    pending: number;
    in_period: number;
    completion_rate: number;
  };
  revenue: {
    total_donations: number;
    period_donations: number;
    donation_count: number;
    sponsor_revenue: number;
    badge_revenue: number;
    total_revenue: number;
  };
}

interface TrendData {
  date: string;
  revenue?: number;
  count?: number;
  new_users?: number;
  new_volunteers?: number;
}

interface ParishData {
  parish_id: string;
  parish_name: string;
  region: string;
  total_users: number;
  volunteers: number;
  requests: number;
  completed: number;
  completion_rate: number;
  active_sponsors: number;
}

@Component({
  selector: 'app-admin-advanced-analytics',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  template: `
    <div class="analytics-container">
      <!-- Header -->
      <div class="header-section">
        <div class="header-content">
          <h1>
            <i class="fas fa-chart-line"></i>
            Advanced Analytics
          </h1>
          <p class="subtitle">Comprehensive platform insights and performance metrics</p>
        </div>
        <div class="header-actions">
          <select [(ngModel)]="selectedPeriod" (change)="loadAllData()" class="period-select">
            <option value="day">Last 24 Hours</option>
            <option value="week">Last 7 Days</option>
            <option value="month">Last 30 Days</option>
            <option value="quarter">Last Quarter</option>
            <option value="year">Last Year</option>
            <option value="all">All Time</option>
          </select>
          <button (click)="exportData()" class="export-btn">
            <i class="fas fa-download"></i> Export
          </button>
        </div>
      </div>

      <!-- Loading State -->
      <div *ngIf="isLoading" class="loading-container">
        <div class="spinner"></div>
        <p>Loading analytics...</p>
      </div>

      <!-- Main Content -->
      <div *ngIf="!isLoading && overview" class="content">
        <!-- KPI Cards -->
        <div class="kpi-grid">
          <div class="kpi-card revenue">
            <div class="kpi-icon">
              <i class="fas fa-dollar-sign"></i>
            </div>
            <div class="kpi-content">
              <h3>Total Revenue</h3>
              <p class="kpi-value">\${{ overview.revenue.total_revenue | number:'1.2-2' }}</p>
              <span class="kpi-detail">
                \${{ overview.revenue.period_donations | number:'1.2-2' }} this period
              </span>
            </div>
          </div>

          <div class="kpi-card users">
            <div class="kpi-icon">
              <i class="fas fa-users"></i>
            </div>
            <div class="kpi-content">
              <h3>Total Users</h3>
              <p class="kpi-value">{{ overview.users.total | number }}</p>
              <span class="kpi-detail positive">
                +{{ overview.users.new_in_period }} new
              </span>
            </div>
          </div>

          <div class="kpi-card volunteers">
            <div class="kpi-icon">
              <i class="fas fa-hand-holding-heart"></i>
            </div>
            <div class="kpi-content">
              <h3>Volunteers</h3>
              <p class="kpi-value">{{ overview.users.total_volunteers | number }}</p>
              <span class="kpi-detail">
                {{ overview.users.verification_rate }}% verified
              </span>
            </div>
          </div>

          <div class="kpi-card requests">
            <div class="kpi-icon">
              <i class="fas fa-hands-helping"></i>
            </div>
            <div class="kpi-content">
              <h3>Requests</h3>
              <p class="kpi-value">{{ overview.requests.total | number }}</p>
              <span class="kpi-detail">
                {{ overview.requests.completion_rate }}% completed
              </span>
            </div>
          </div>
        </div>

        <!-- Charts Section -->
        <div class="charts-section">
          <!-- Revenue Trend -->
          <div class="chart-card">
            <h3><i class="fas fa-chart-area"></i> Revenue Trend</h3>
            <div class="chart-container">
              <div class="simple-chart" *ngIf="revenueTrends.length > 0">
                <div class="chart-bars">
                  <div *ngFor="let item of revenueTrends" 
                       class="bar-container"
                       [title]="item.date + ': $' + (item.revenue || 0)">
                    <div class="bar" 
                         [style.height.%]="getBarHeight(item.revenue || 0, maxRevenue)">
                    </div>
                    <span class="bar-label">{{ formatDate(item.date) }}</span>
                  </div>
                </div>
              </div>
              <p *ngIf="revenueTrends.length === 0" class="no-data">No revenue data for this period</p>
            </div>
          </div>

          <!-- User Growth -->
          <div class="chart-card">
            <h3><i class="fas fa-user-plus"></i> User Growth</h3>
            <div class="chart-container">
              <div class="simple-chart" *ngIf="userGrowth.length > 0">
                <div class="chart-bars growth">
                  <div *ngFor="let item of userGrowth" 
                       class="bar-container"
                       [title]="item.date + ': ' + (item.new_users || 0) + ' users'">
                    <div class="bar users-bar" 
                         [style.height.%]="getBarHeight(item.new_users || 0, maxUsers)">
                    </div>
                    <span class="bar-label">{{ formatDate(item.date) }}</span>
                  </div>
                </div>
              </div>
              <p *ngIf="userGrowth.length === 0" class="no-data">No growth data for this period</p>
            </div>
          </div>
        </div>

        <!-- Parish Performance Table -->
        <div class="table-card">
          <h3><i class="fas fa-map-marker-alt"></i> Parish Performance</h3>
          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Parish</th>
                  <th>Region</th>
                  <th>Users</th>
                  <th>Volunteers</th>
                  <th>Requests</th>
                  <th>Completion</th>
                  <th>Sponsors</th>
                </tr>
              </thead>
              <tbody>
                <tr *ngFor="let parish of parishData">
                  <td class="parish-name">{{ parish.parish_name }}</td>
                  <td>{{ parish.region }}</td>
                  <td>{{ parish.total_users }}</td>
                  <td>{{ parish.volunteers }}</td>
                  <td>{{ parish.requests }}</td>
                  <td>
                    <div class="progress-bar">
                      <div class="progress" [style.width.%]="parish.completion_rate"></div>
                      <span>{{ parish.completion_rate }}%</span>
                    </div>
                  </td>
                  <td>
                    <span class="sponsor-badge" [class.active]="parish.active_sponsors > 0">
                      {{ parish.active_sponsors }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Category Breakdown -->
        <div class="category-card" *ngIf="categoryData.length > 0">
          <h3><i class="fas fa-tags"></i> Request Categories</h3>
          <div class="category-grid">
            <div *ngFor="let cat of categoryData" class="category-item">
              <div class="category-header">
                <span class="category-icon">{{ getCategoryIcon(cat.category) }}</span>
                <span class="category-name">{{ cat.category | titlecase }}</span>
              </div>
              <div class="category-stats">
                <div class="stat">
                  <span class="stat-value">{{ cat.total }}</span>
                  <span class="stat-label">Total</span>
                </div>
                <div class="stat">
                  <span class="stat-value completed">{{ cat.completed }}</span>
                  <span class="stat-label">Done</span>
                </div>
                <div class="stat">
                  <span class="stat-value">{{ cat.completion_rate }}%</span>
                  <span class="stat-label">Rate</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .analytics-container {
      padding: 24px;
      max-width: 1400px;
      margin: 0 auto;
    }

    .header-section {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 32px;
      flex-wrap: wrap;
      gap: 16px;
    }

    .header-content h1 {
      font-size: 28px;
      font-weight: 700;
      color: #1f2937;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .header-content h1 i {
      color: #10b981;
    }

    .subtitle {
      color: #6b7280;
      margin-top: 4px;
    }

    .header-actions {
      display: flex;
      gap: 12px;
    }

    .period-select {
      padding: 10px 16px;
      border: 1px solid #d1d5db;
      border-radius: 8px;
      background: white;
      font-size: 14px;
      cursor: pointer;
    }

    .export-btn {
      padding: 10px 20px;
      background: #10b981;
      color: white;
      border: none;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: background 0.2s;
    }

    .export-btn:hover {
      background: #059669;
    }

    .loading-container {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 80px;
    }

    .spinner {
      width: 48px;
      height: 48px;
      border: 4px solid #e5e7eb;
      border-top-color: #10b981;
      border-radius: 50%;
      animation: spin 1s linear infinite;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 20px;
      margin-bottom: 32px;
    }

    .kpi-card {
      background: white;
      border-radius: 16px;
      padding: 24px;
      display: flex;
      align-items: center;
      gap: 20px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      border: 1px solid #e5e7eb;
    }

    .kpi-icon {
      width: 56px;
      height: 56px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      color: white;
    }

    .kpi-card.revenue .kpi-icon { background: linear-gradient(135deg, #10b981, #059669); }
    .kpi-card.users .kpi-icon { background: linear-gradient(135deg, #3b82f6, #2563eb); }
    .kpi-card.volunteers .kpi-icon { background: linear-gradient(135deg, #f59e0b, #d97706); }
    .kpi-card.requests .kpi-icon { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }

    .kpi-content h3 {
      font-size: 14px;
      color: #6b7280;
      font-weight: 500;
      margin-bottom: 4px;
    }

    .kpi-value {
      font-size: 28px;
      font-weight: 700;
      color: #1f2937;
    }

    .kpi-detail {
      font-size: 13px;
      color: #6b7280;
    }

    .kpi-detail.positive {
      color: #10b981;
    }

    .charts-section {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
      gap: 24px;
      margin-bottom: 32px;
    }

    .chart-card, .table-card, .category-card {
      background: white;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      border: 1px solid #e5e7eb;
    }

    .chart-card h3, .table-card h3, .category-card h3 {
      font-size: 18px;
      font-weight: 600;
      color: #1f2937;
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .chart-card h3 i, .table-card h3 i, .category-card h3 i {
      color: #10b981;
    }

    .chart-container {
      height: 200px;
    }

    .simple-chart {
      height: 100%;
      display: flex;
      flex-direction: column;
    }

    .chart-bars {
      flex: 1;
      display: flex;
      align-items: flex-end;
      gap: 8px;
      padding-bottom: 24px;
    }

    .bar-container {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      height: 100%;
    }

    .bar {
      width: 100%;
      max-width: 40px;
      background: linear-gradient(180deg, #10b981 0%, #059669 100%);
      border-radius: 4px 4px 0 0;
      min-height: 4px;
      transition: height 0.3s ease;
    }

    .chart-bars.growth .bar {
      background: linear-gradient(180deg, #3b82f6 0%, #2563eb 100%);
    }

    .bar-label {
      font-size: 10px;
      color: #6b7280;
      margin-top: 8px;
      text-align: center;
    }

    .no-data {
      text-align: center;
      color: #9ca3af;
      padding: 40px;
    }

    .table-responsive {
      overflow-x: auto;
    }

    .data-table {
      width: 100%;
      border-collapse: collapse;
    }

    .data-table th, .data-table td {
      padding: 12px 16px;
      text-align: left;
      border-bottom: 1px solid #e5e7eb;
    }

    .data-table th {
      background: #f9fafb;
      font-weight: 600;
      color: #374151;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .data-table td {
      color: #4b5563;
    }

    .parish-name {
      font-weight: 600;
      color: #1f2937;
    }

    .progress-bar {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .progress-bar .progress {
      width: 60px;
      height: 6px;
      background: #e5e7eb;
      border-radius: 3px;
      overflow: hidden;
    }

    .progress-bar .progress::after {
      content: '';
      display: block;
      height: 100%;
      background: #10b981;
      width: var(--progress, 0%);
    }

    .sponsor-badge {
      display: inline-block;
      padding: 4px 10px;
      background: #f3f4f6;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 500;
    }

    .sponsor-badge.active {
      background: #d1fae5;
      color: #059669;
    }

    .category-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
    }

    .category-item {
      background: #f9fafb;
      border-radius: 12px;
      padding: 16px;
    }

    .category-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
    }

    .category-icon {
      font-size: 20px;
    }

    .category-name {
      font-weight: 600;
      color: #1f2937;
    }

    .category-stats {
      display: flex;
      justify-content: space-between;
    }

    .stat {
      text-align: center;
    }

    .stat-value {
      display: block;
      font-size: 18px;
      font-weight: 700;
      color: #1f2937;
    }

    .stat-value.completed {
      color: #10b981;
    }

    .stat-label {
      font-size: 11px;
      color: #6b7280;
      text-transform: uppercase;
    }

    @media (max-width: 768px) {
      .header-section {
        flex-direction: column;
        align-items: flex-start;
      }

      .charts-section {
        grid-template-columns: 1fr;
      }

      .kpi-grid {
        grid-template-columns: 1fr 1fr;
      }
    }
  `]
})
export class AdminAdvancedAnalyticsComponent implements OnInit {
  private http = inject(HttpClient);
  private cdr = inject(ChangeDetectorRef);
  
  selectedPeriod = 'month';
  isLoading = true;
  
  overview: OverviewData | null = null;
  revenueTrends: TrendData[] = [];
  userGrowth: TrendData[] = [];
  parishData: ParishData[] = [];
  categoryData: any[] = [];
  
  maxRevenue = 0;
  maxUsers = 0;
  
  private loadCount = 0;
  private totalLoads = 5;

  ngOnInit() {
    this.loadAllData();
  }

  private getAuthHeaders(): HttpHeaders {
    const token = localStorage.getItem('token');
    return new HttpHeaders({
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    });
  }
  
  private checkLoadComplete() {
    this.loadCount++;
    if (this.loadCount >= this.totalLoads) {
      this.isLoading = false;
      this.cdr.detectChanges();
    }
  }

  loadAllData() {
    this.isLoading = true;
    this.loadCount = 0;
    
    // Load overview
    this.http.get<OverviewData>(
      `${environment.apiUrl}/admin/analytics/overview?period=${this.selectedPeriod}`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        this.overview = data;
        this.checkLoadComplete();
      },
      error: (err) => {
        console.error('Failed to load overview:', err);
        this.checkLoadComplete();
      }
    });

    // Load revenue trends
    this.http.get<any>(
      `${environment.apiUrl}/admin/analytics/revenue-trends?period=${this.selectedPeriod}`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        this.revenueTrends = data.trends || [];
        this.maxRevenue = Math.max(...this.revenueTrends.map(t => t.revenue || 0), 1);
        this.checkLoadComplete();
      },
      error: (err) => {
        console.error('Failed to load revenue trends:', err);
        this.checkLoadComplete();
      }
    });

    // Load user growth
    this.http.get<any>(
      `${environment.apiUrl}/admin/analytics/user-growth?period=${this.selectedPeriod}`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        this.userGrowth = data.trends || [];
        this.maxUsers = Math.max(...this.userGrowth.map(t => t.new_users || 0), 1);
        this.checkLoadComplete();
      },
      error: (err) => {
        console.error('Failed to load user growth:', err);
        this.checkLoadComplete();
      }
    });

    // Load parish performance
    this.http.get<any>(
      `${environment.apiUrl}/admin/analytics/parish-performance`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        this.parishData = data.parishes || [];
        this.checkLoadComplete();
      },
      error: (err) => {
        console.error('Failed to load parish data:', err);
        this.checkLoadComplete();
      }
    });

    // Load request categories
    this.http.get<any>(
      `${environment.apiUrl}/admin/analytics/request-categories?period=${this.selectedPeriod}`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        this.categoryData = data.categories || [];
        this.checkLoadComplete();
      },
      error: (err) => {
        console.error('Failed to load categories:', err);
        this.checkLoadComplete();
      }
    });
  }

  getBarHeight(value: number, max: number): number {
    if (max === 0) return 5;
    return Math.max((value / max) * 100, 5);
  }

  formatDate(dateStr: string): string {
    if (!dateStr) return '';
    const parts = dateStr.split('-');
    if (parts.length === 3) {
      return `${parts[1]}/${parts[2]}`;
    }
    return dateStr.slice(-5);
  }

  getCategoryIcon(category: string): string {
    const icons: { [key: string]: string } = {
      'medical': '🏥',
      'transport': '🚗',
      'shopping': '🛒',
      'companionship': '👥',
      'household': '🏠',
      'financial': '💰',
      'education': '📚',
      'other': '📋'
    };
    return icons[category] || '📋';
  }

  exportData() {
    this.http.get<any>(
      `${environment.apiUrl}/admin/analytics/export?period=${this.selectedPeriod}`,
      { headers: this.getAuthHeaders() }
    ).subscribe({
      next: (data) => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `jamaica-care-analytics-${this.selectedPeriod}.json`;
        a.click();
        window.URL.revokeObjectURL(url);
      },
      error: (err) => console.error('Failed to export:', err)
    });
  }
}
