import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-verify-email',
  templateUrl: './verify-email.html',
  standalone: true,
  imports: [CommonModule, RouterModule],
  styleUrls: ['./verify-email.css']
})
export class VerifyEmailComponent implements OnInit {
  private http = inject(HttpClient);
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  
  status: 'loading' | 'success' | 'error' | 'expired' = 'loading';
  errorMessage = '';
  
  ngOnInit(): void {
    const token = this.route.snapshot.params['token'];
    if (token) {
      this.verifyEmail(token);
    } else {
      this.status = 'error';
      this.errorMessage = 'Invalid verification link';
    }
  }
  
  verifyEmail(token: string): void {
    this.http.get<{ success: boolean; message: string }>(`${environment.apiUrl}/auth/verify-email/${token}`)
      .subscribe({
        next: () => {
          this.status = 'success';
          // Redirect to login after 3 seconds
          setTimeout(() => this.router.navigate(['/login']), 3000);
        },
        error: (err) => {
          if (err.error?.detail?.includes('expired')) {
            this.status = 'expired';
          } else {
            this.status = 'error';
          }
          this.errorMessage = err.error?.detail || 'Verification failed';
        }
      });
  }
}
