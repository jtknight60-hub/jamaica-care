import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { environment } from '../../environments/environment';

interface ImpactStats {
  user: {
    id: string;
    name: string;
    avatar_url: string;
    parish: string;
    member_since: string;
  };
  stats: {
    total_people_helped: number;
    requests_completed: number;
    monthly_completions: number;
    weekly_completions: number;
    points: number;
    level: number;
    badges: any[];
    total_hours: number;
    monthly_hours: number;
    rank: number;
    total_volunteers: number;
    percentile: number;
  };
  achievements: {
    is_verified: boolean;
    training_completed: boolean;
    badge_count: number;
  };
}

interface Milestone {
  id: string;
  name: string;
  description: string;
  target: number;
  current: number;
  completed: boolean;
  icon: string;
  color?: string;
}

interface BadgeCard {
  badge_id: string;
  badge_name: string;
  badge_icon: string;
  badge_color: string;
  is_earned: boolean;
  progress: {
    current: number;
    target: number;
    percentage: number;
  };
  share_text: string;
  share_urls: {
    twitter: string;
    facebook: string;
    whatsapp: string;
  };
}

@Component({
  selector: 'app-impact-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './impact-dashboard.html',
  styleUrls: ['./impact-dashboard.css']
})
export class ImpactDashboardComponent implements OnInit {
  private http = inject(HttpClient);
  private toastr = inject(ToastrService);
  private cdr = inject(ChangeDetectorRef);

  loading = true;
  stats: ImpactStats | null = null;
  milestones: Milestone[] = [];
  milestonesCompleted = 0;
  shareText = '';
  showShareModal = false;
  
  // Badge sharing
  showBadgeModal = false;
  selectedBadge: BadgeCard | null = null;
  loadingBadge = false;

  ngOnInit() {
    this.loadStats();
    this.loadMilestones();
  }

  loadStats() {
    this.http.get<ImpactStats>(`${environment.apiUrl}/impact/stats`).subscribe({
      next: (data) => {
        this.stats = data;
        this.loading = false;
        this.generateShareText();
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.toastr.error('Failed to load impact stats');
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  loadMilestones() {
    this.http.get<any>(`${environment.apiUrl}/impact/milestones`).subscribe({
      next: (data) => {
        this.milestones = data.milestones;
        this.milestonesCompleted = data.completed_count;
        this.cdr.detectChanges();
      },
      error: () => {}
    });
  }

  generateShareText() {
    if (this.stats) {
      this.shareText = `I've helped ${this.stats.stats.total_people_helped} people through Jamaica Care! 🇯🇲 Join me in making a difference. #JamaicaCare #Volunteer`;
    }
  }

  openShareModal() {
    this.showShareModal = true;
  }

  closeShareModal() {
    this.showShareModal = false;
  }

  // Badge sharing methods
  openBadgeShareModal(milestone: Milestone) {
    this.loadingBadge = true;
    this.showBadgeModal = true;
    
    this.http.get<BadgeCard>(`${environment.apiUrl}/impact/badge-card/${milestone.id}`).subscribe({
      next: (data) => {
        this.selectedBadge = data;
        this.loadingBadge = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.toastr.error('Failed to load badge card');
        this.loadingBadge = false;
        this.showBadgeModal = false;
        this.cdr.detectChanges();
      }
    });
  }

  closeBadgeModal() {
    this.showBadgeModal = false;
    this.selectedBadge = null;
  }

  shareBadgeOnTwitter() {
    if (this.selectedBadge) {
      window.open(this.selectedBadge.share_urls.twitter, '_blank');
    }
  }

  shareBadgeOnFacebook() {
    if (this.selectedBadge) {
      window.open(this.selectedBadge.share_urls.facebook, '_blank');
    }
  }

  shareBadgeOnWhatsApp() {
    if (this.selectedBadge) {
      window.open(this.selectedBadge.share_urls.whatsapp, '_blank');
    }
  }

  copyBadgeShareLink() {
    if (this.selectedBadge) {
      navigator.clipboard.writeText(this.selectedBadge.share_text + ' https://jamaica-care.com');
      this.toastr.success('Copied to clipboard!');
    }
  }

  shareOnTwitter() {
    const url = encodeURIComponent('https://jamaica-care.com');
    const text = encodeURIComponent(this.shareText);
    window.open(`https://twitter.com/intent/tweet?text=${text}&url=${url}`, '_blank');
  }

  shareOnFacebook() {
    const url = encodeURIComponent('https://jamaica-care.com');
    window.open(`https://www.facebook.com/sharer/sharer.php?u=${url}`, '_blank');
  }

  shareOnWhatsApp() {
    const text = encodeURIComponent(this.shareText + ' https://jamaica-care.com');
    window.open(`https://wa.me/?text=${text}`, '_blank');
  }

  copyShareLink() {
    navigator.clipboard.writeText(this.shareText + ' https://jamaica-care.com');
    this.toastr.success('Copied to clipboard!');
  }

  getProgressPercentage(current: number, target: number): number {
    return Math.min((current / target) * 100, 100);
  }

  getLevelColor(level: number): string {
    const colors = ['#64748b', '#10b981', '#3b82f6', '#8b5cf6', '#f59e0b', '#ef4444'];
    return colors[Math.min(level - 1, colors.length - 1)];
  }

  getInitials(name: string): string {
    if (!name) return '?';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().substring(0, 2);
  }
}
