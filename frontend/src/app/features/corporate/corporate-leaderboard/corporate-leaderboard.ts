import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { RouterModule } from '@angular/router';
import { CorporateService } from '../../../services/corporate.service';

@Component({
  selector: 'app-corporate-leaderboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './corporate-leaderboard.html',
  styleUrls: ['./corporate-leaderboard.css']
})
export class CorporateLeaderboardComponent implements OnInit {
  private corporateService = inject(CorporateService);
  
  leaderboard: any[] = [];
  isLoading = true;
  
  ngOnInit(): void {
    this.loadLeaderboard();
  }
  
  loadLeaderboard(): void {
    this.corporateService.getLeaderboard().subscribe({
      next: (res) => {
        this.leaderboard = res.leaderboard || [];
        this.isLoading = false;
      },
      error: () => {
        this.isLoading = false;
      }
    });
  }
}
