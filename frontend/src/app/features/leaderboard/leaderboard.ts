import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { TranslationService } from '../../services/translation.service';

interface LeaderboardEntry {
  rank: number;
  user_id: string;
  name: string;
  avatar_url: string;
  parish: string;
  is_verified: boolean;
  total_points: number;
  level: number;
  requests_completed: number;
  badges: string[];
  badge_count: number;
}

interface ParishStats {
  parish_id: string;
  parish_name: string;
  region: string;
  volunteer_count: number;
  total_points: number;
  requests_completed: number;
}

@Component({
  selector: 'app-leaderboard',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  templateUrl: './leaderboard.html',
  styleUrl: './leaderboard.css'
})
export class LeaderboardComponent implements OnInit {
  private http = inject(HttpClient);
  private cdr = inject(ChangeDetectorRef);
  public translationService = inject(TranslationService);

  leaderboard: LeaderboardEntry[] = [];
  parishStats: ParishStats[] = [];
  loading = true;
  activeTab: 'volunteers' | 'parishes' = 'volunteers';
  selectedParish = '';
  
  parishes = [
    { id: 'kingston', name: 'Kingston' },
    { id: 'st_andrew', name: 'St. Andrew' },
    { id: 'st_thomas', name: 'St. Thomas' },
    { id: 'portland', name: 'Portland' },
    { id: 'st_mary', name: 'St. Mary' },
    { id: 'st_ann', name: 'St. Ann' },
    { id: 'trelawny', name: 'Trelawny' },
    { id: 'st_james', name: 'St. James' },
    { id: 'hanover', name: 'Hanover' },
    { id: 'westmoreland', name: 'Westmoreland' },
    { id: 'st_elizabeth', name: 'St. Elizabeth' },
    { id: 'manchester', name: 'Manchester' },
    { id: 'clarendon', name: 'Clarendon' },
    { id: 'st_catherine', name: 'St. Catherine' }
  ];

  ngOnInit() {
    this.loadLeaderboard();
    this.loadParishStats();
  }

  loadLeaderboard() {
    this.loading = true;
    let url = `${environment.apiUrl}/leaderboard?limit=50`;
    if (this.selectedParish) {
      url += `&parish=${this.selectedParish}`;
    }
    
    this.http.get<any>(url).subscribe({
      next: (data) => {
        this.leaderboard = data.leaderboard || [];
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.leaderboard = [];
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  loadParishStats() {
    this.http.get<any>(`${environment.apiUrl}/leaderboard/parish-stats`).subscribe({
      next: (data) => {
        this.parishStats = data.parish_stats || [];
        this.cdr.detectChanges();
      },
      error: () => {
        this.parishStats = [];
        this.cdr.detectChanges();
      }
    });
  }

  onParishChange() {
    this.loadLeaderboard();
  }

  setTab(tab: 'volunteers' | 'parishes') {
    this.activeTab = tab;
  }

  getRankClass(rank: number): string {
    if (rank === 1) return 'gold';
    if (rank === 2) return 'silver';
    if (rank === 3) return 'bronze';
    return '';
  }

  getRankIcon(rank: number): string {
    if (rank === 1) return 'fa-crown';
    if (rank === 2) return 'fa-medal';
    if (rank === 3) return 'fa-award';
    return '';
  }

  getLevelColor(level: number): string {
    if (level >= 10) return '#fbbf24'; // Gold
    if (level >= 7) return '#a855f7'; // Purple
    if (level >= 5) return '#3b82f6'; // Blue
    if (level >= 3) return '#10b981'; // Green
    return '#64748b'; // Gray
  }

  formatPoints(points: number | undefined | null): string {
    if (points === undefined || points === null) {
      return '0';
    }
    if (points >= 1000) {
      return (points / 1000).toFixed(1) + 'k';
    }
    return points.toString();
  }

  getInitials(name: string): string {
    if (!name) return '?';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || '?';
  }
}
