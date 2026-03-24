import { Component, Input, OnInit, OnChanges, SimpleChanges, inject, ChangeDetectorRef, ChangeDetectionStrategy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { VolunteerMatchService, MatchedVolunteer } from '../../../services/volunteer-match.service';

@Component({
  selector: 'app-matched-volunteers',
  standalone: true,
  imports: [CommonModule, RouterModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="matched-volunteers-section" data-testid="matched-volunteers-section">
      <div class="section-header">
        <h5 class="mb-0">
          <i class="fas fa-users me-2"></i>
          Matched Volunteers
          <span class="badge bg-primary ms-2" *ngIf="volunteers.length">{{ volunteers.length }}</span>
        </h5>
        <span class="text-muted small" *ngIf="parishFilter">
          <i class="fas fa-map-marker-alt me-1"></i>{{ formatParish(parishFilter) }}
        </span>
      </div>

      <!-- Loading State -->
      <div *ngIf="loading" class="text-center py-4">
        <div class="spinner-border spinner-border-sm text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="text-muted small mt-2 mb-0">Finding volunteers...</p>
      </div>

      <!-- Empty State -->
      <div *ngIf="!loading && volunteers.length === 0" class="empty-state">
        <i class="fas fa-user-slash text-muted"></i>
        <p class="text-muted mb-0">No volunteers found in this area.</p>
        <small class="text-muted">Try expanding your search or check back later.</small>
      </div>

      <!-- Volunteer Cards -->
      <div class="volunteers-grid" *ngIf="!loading && volunteers.length > 0">
        <div 
          class="volunteer-card" 
          *ngFor="let volunteer of volunteers; let i = index"
          [attr.data-testid]="'volunteer-card-' + i">
          
          <div class="volunteer-avatar">
            <img 
              *ngIf="volunteer.avatar_url" 
              [src]="volunteer.avatar_url" 
              [alt]="volunteer.name"
              class="avatar-img">
            <div *ngIf="!volunteer.avatar_url" class="avatar-placeholder">
              {{ getInitials(volunteer.name) }}
            </div>
            <div class="verified-badge" *ngIf="volunteer.is_verified" title="Verified">
              <i class="fas fa-check"></i>
            </div>
          </div>

          <div class="volunteer-info">
            <h6 class="volunteer-name">{{ volunteer.name }}</h6>
            <div class="volunteer-meta">
              <span class="parish-tag" *ngIf="volunteer.parish">
                <i class="fas fa-map-pin"></i>
                {{ formatParish(volunteer.parish) }}
              </span>
              <span class="distance-tag" *ngIf="volunteer.distance_km !== undefined">
                <i class="fas fa-location-arrow"></i>
                {{ volunteer.distance_km | number:'1.1-1' }} km
              </span>
            </div>
          </div>

          <div class="volunteer-stats" *ngIf="volunteer.stats">
            <div class="stat-badge" title="Level">
              <i class="fas fa-star" [style.color]="getLevelColor(volunteer.stats.level)"></i>
              <span>{{ volunteer.stats.level }}</span>
            </div>
            <div class="stat-badge" title="Completed">
              <i class="fas fa-hands-helping"></i>
              <span>{{ volunteer.stats.requests_completed }}</span>
            </div>
          </div>

          <div class="match-score" [title]="'Match Score: ' + volunteer.match_score">
            <div class="score-bar">
              <div class="score-fill" [style.width.%]="volunteer.match_score"></div>
            </div>
            <span class="score-label">{{ volunteer.match_score }}% match</span>
          </div>
        </div>
      </div>

      <!-- Refresh Button -->
      <div class="text-center mt-3" *ngIf="!loading && showRefresh">
        <button class="btn btn-outline-primary btn-sm" (click)="loadVolunteers()" data-testid="refresh-volunteers-btn">
          <i class="fas fa-sync-alt me-2"></i>Refresh
        </button>
      </div>
    </div>
  `,
  styles: [`
    .matched-volunteers-section {
      background: white;
      border-radius: 12px;
      padding: 1.25rem;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1rem;
      padding-bottom: 0.75rem;
      border-bottom: 1px solid #e5e7eb;
    }

    .section-header h5 {
      font-weight: 600;
      color: #1f2937;
    }

    .empty-state {
      text-align: center;
      padding: 2rem 1rem;
    }

    .empty-state i {
      font-size: 2.5rem;
      margin-bottom: 1rem;
    }

    .volunteers-grid {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .volunteer-card {
      display: flex;
      align-items: center;
      gap: 1rem;
      padding: 0.875rem;
      background: #f9fafb;
      border-radius: 10px;
      transition: all 0.2s ease;
    }

    .volunteer-card:hover {
      background: #f3f4f6;
      transform: translateX(4px);
    }

    .volunteer-avatar {
      position: relative;
      flex-shrink: 0;
    }

    .avatar-img,
    .avatar-placeholder {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      object-fit: cover;
    }

    .avatar-placeholder {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
      font-size: 1rem;
    }

    .verified-badge {
      position: absolute;
      bottom: -2px;
      right: -2px;
      width: 18px;
      height: 18px;
      background: #10b981;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      border: 2px solid white;
    }

    .verified-badge i {
      color: white;
      font-size: 0.6rem;
    }

    .volunteer-info {
      flex: 1;
      min-width: 0;
    }

    .volunteer-name {
      font-weight: 600;
      color: #1f2937;
      margin-bottom: 0.25rem;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .volunteer-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      font-size: 0.75rem;
    }

    .parish-tag,
    .distance-tag {
      display: inline-flex;
      align-items: center;
      gap: 0.25rem;
      color: #6b7280;
    }

    .parish-tag i,
    .distance-tag i {
      font-size: 0.65rem;
    }

    .volunteer-stats {
      display: flex;
      gap: 0.5rem;
    }

    .stat-badge {
      display: flex;
      align-items: center;
      gap: 0.25rem;
      padding: 0.25rem 0.5rem;
      background: white;
      border-radius: 6px;
      font-size: 0.75rem;
      color: #4b5563;
    }

    .stat-badge i {
      font-size: 0.7rem;
    }

    .match-score {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 0.25rem;
      min-width: 70px;
    }

    .score-bar {
      width: 100%;
      height: 6px;
      background: #e5e7eb;
      border-radius: 3px;
      overflow: hidden;
    }

    .score-fill {
      height: 100%;
      background: linear-gradient(90deg, #10b981 0%, #059669 100%);
      border-radius: 3px;
      transition: width 0.3s ease;
    }

    .score-label {
      font-size: 0.7rem;
      color: #6b7280;
    }

    @media (max-width: 576px) {
      .volunteer-card {
        flex-wrap: wrap;
      }

      .volunteer-stats {
        order: 4;
        width: 100%;
        justify-content: flex-start;
        margin-top: 0.5rem;
        padding-top: 0.5rem;
        border-top: 1px solid #e5e7eb;
      }

      .match-score {
        min-width: 60px;
      }
    }
  `]
})
export class MatchedVolunteersComponent implements OnInit, OnChanges {
  @Input() parish?: string;
  @Input() requestId?: string;
  @Input() latitude?: number;
  @Input() longitude?: number;
  @Input() showRefresh = true;
  @Input() limit = 5;

  private volunteerMatchService = inject(VolunteerMatchService);
  private cdr = inject(ChangeDetectorRef);

  volunteers: MatchedVolunteer[] = [];
  loading = false;
  parishFilter?: string;

  ngOnInit() {
    // Only load if we have at least some input to work with
    if (this.parish || this.requestId || (this.latitude != null && this.longitude != null)) {
      this.loadVolunteers();
    }
  }

  ngOnChanges(changes: SimpleChanges) {
    // Only reload if the values actually changed and have real values
    const shouldReload = (changes['parish'] && changes['parish'].currentValue) ||
                         (changes['requestId'] && changes['requestId'].currentValue) ||
                         (changes['latitude'] && changes['latitude'].currentValue != null) ||
                         (changes['longitude'] && changes['longitude'].currentValue != null);
    
    if (shouldReload) {
      this.loadVolunteers();
    }
  }

  loadVolunteers() {
    // Don't load if no useful inputs
    if (!this.parish && !this.requestId && (this.latitude === undefined || this.latitude === null) && (this.longitude === undefined || this.longitude === null)) {
      this.loading = false;
      this.volunteers = [];
      this.cdr.markForCheck();
      return;
    }

    this.loading = true;
    this.cdr.markForCheck();

    // If coordinates are provided (not null/undefined), use nearby search
    if (this.latitude != null && this.longitude != null) {
      this.volunteerMatchService.getNearbyVolunteers(this.latitude, this.longitude, 100, this.limit).subscribe({
        next: (response) => {
          this.volunteers = response.volunteers;
          this.loading = false;
          this.cdr.markForCheck();
        },
        error: () => {
          this.volunteers = [];
          this.loading = false;
          this.cdr.markForCheck();
        }
      });
    } else {
      // Use parish-based matching
      this.volunteerMatchService.getMatchedVolunteers(this.parish, this.requestId, this.limit).subscribe({
        next: (response) => {
          this.volunteers = response.volunteers;
          this.parishFilter = response.parish_filter;
          this.loading = false;
          this.cdr.markForCheck();
        },
        error: () => {
          this.volunteers = [];
          this.loading = false;
          this.cdr.markForCheck();
        }
      });
    }
  }

  getInitials(name: string): string {
    if (!name) return '?';
    return name.split(' ').map(n => n[0] || '').join('').toUpperCase().slice(0, 2) || '?';
  }

  formatParish(parish: string | null | undefined): string {
    if (!parish) return '';
    return parish.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  }

  getLevelColor(level: number | null | undefined): string {
    if (!level) return '#64748b';
    if (level >= 10) return '#fbbf24';
    if (level >= 7) return '#a855f7';
    if (level >= 5) return '#3b82f6';
    if (level >= 3) return '#10b981';
    return '#64748b';
  }
}
