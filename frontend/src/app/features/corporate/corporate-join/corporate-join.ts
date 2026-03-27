import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { CorporateService } from '../../../services/corporate.service';

@Component({
  selector: 'app-corporate-join',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './corporate-join.html',
  styleUrls: ['./corporate-join.css']
})
export class CorporateJoinComponent implements OnInit {
  private corporateService = inject(CorporateService);
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  
  inviteCode = '';
  isJoining = false;
  successMessage = '';
  errorMessage = '';
  
  ngOnInit(): void {
    // Check for code in URL params
    this.route.params.subscribe(params => {
      if (params['code']) {
        this.inviteCode = params['code'];
      }
    });
  }
  
  joinCompany(): void {
    if (!this.inviteCode) return;
    
    this.isJoining = true;
    this.errorMessage = '';
    this.successMessage = '';
    
    this.corporateService.joinCompany(this.inviteCode).subscribe({
      next: (res) => {
        this.isJoining = false;
        this.successMessage = res.message || 'Successfully joined!';
        setTimeout(() => {
          this.router.navigate(['/corporate']);
        }, 2000);
      },
      error: (err) => {
        this.isJoining = false;
        this.errorMessage = err.error?.detail || 'Failed to join. Please check the code and try again.';
      }
    });
  }
}
