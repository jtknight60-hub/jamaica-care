import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { CorporateService, Company } from '../../../services/corporate.service';
import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-corporate-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './corporate-dashboard.html',
  styleUrls: ['./corporate-dashboard.css']
})
export class CorporateDashboardComponent implements OnInit {
  private corporateService = inject(CorporateService);
  private authService = inject(AuthService);
  
  isLoading = true;
  company: Company | null = null;
  membership: any = null;
  dashboardData: any = null;
  
  // Invite modal
  showInviteModal = false;
  inviteEmail = '';
  inviteMaxUses = 1;
  inviteExpiresDays = 7;
  isCreatingInvite = false;
  generatedInvite: any = null;
  
  // Event modal
  showEventModal = false;
  isCreatingEvent = false;
  newEvent = {
    title: '',
    description: '',
    event_date: '',
    duration_hours: 2,
    location: '',
    parish: '',
    category: '',
    max_participants: 0
  };
  
  parishes = [
    'Kingston', 'St. Andrew', 'St. Thomas', 'Portland', 'St. Mary',
    'St. Ann', 'Trelawny', 'St. James', 'Hanover', 'Westmoreland',
    'St. Elizabeth', 'Manchester', 'Clarendon', 'St. Catherine'
  ];
  
  get inviteLink(): string {
    if (!this.generatedInvite?.code) return '';
    return `${window.location.origin}/corporate/join/${this.generatedInvite.code}`;
  }
  
  ngOnInit(): void {
    this.loadCompanyData();
  }
  
  loadCompanyData(): void {
    this.isLoading = true;
    this.corporateService.getMyCompany().subscribe({
      next: (res) => {
        this.company = res.company;
        this.membership = res.membership;
        
        if (this.company?.status === 'verified') {
          this.loadDashboard();
        } else {
          this.isLoading = false;
        }
      },
      error: () => {
        this.isLoading = false;
      }
    });
  }
  
  loadDashboard(): void {
    this.corporateService.getDashboard().subscribe({
      next: (data) => {
        this.dashboardData = data;
        this.isLoading = false;
      },
      error: () => {
        this.isLoading = false;
      }
    });
  }
  
  createInvite(): void {
    this.isCreatingInvite = true;
    this.corporateService.createInvite({
      email: this.inviteEmail || null,
      max_uses: this.inviteMaxUses,
      expires_days: this.inviteExpiresDays
    }).subscribe({
      next: (res) => {
        this.generatedInvite = res.invite;
        this.isCreatingInvite = false;
      },
      error: () => {
        this.isCreatingInvite = false;
        alert('Failed to create invite');
      }
    });
  }
  
  copyInviteLink(): void {
    navigator.clipboard.writeText(this.inviteLink).then(() => {
      alert('Invite link copied to clipboard!');
    });
  }
  
  createEvent(): void {
    this.isCreatingEvent = true;
    this.corporateService.createEvent(this.newEvent).subscribe({
      next: () => {
        this.isCreatingEvent = false;
        this.showEventModal = false;
        this.newEvent = {
          title: '', description: '', event_date: '', duration_hours: 2,
          location: '', parish: '', category: '', max_participants: 0
        };
        this.loadDashboard();
        alert('Event created successfully!');
      },
      error: () => {
        this.isCreatingEvent = false;
        alert('Failed to create event');
      }
    });
  }
  
  downloadCSRReport(): void {
    this.corporateService.getCSRReport('json').subscribe({
      next: (data) => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `csr_report_${this.company?.name || 'company'}.json`;
        a.click();
        URL.revokeObjectURL(url);
      },
      error: () => {
        alert('Failed to download report');
      }
    });
  }
}
