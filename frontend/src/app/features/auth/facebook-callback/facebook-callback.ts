import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { AuthService } from '../../../services/auth.service';

@Component({
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="callback-container" data-testid="facebook-callback-page">
      <div class="callback-card">
        <div *ngIf="!error" class="loading-state">
          <div class="spinner"></div>
          <h2>Signing in with Facebook...</h2>
          <p>Please wait while we complete your authentication.</p>
        </div>
        
        <div *ngIf="error" class="error-state">
          <div class="error-icon">
            <i class="fas fa-exclamation-circle"></i>
          </div>
          <h2>Authentication Failed</h2>
          <p>{{ error }}</p>
          <button class="btn btn-primary" (click)="goToLogin()">
            Back to Login
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .callback-container {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #60a5fa, #38bdf8);
      padding: 20px;
    }
    
    .callback-card {
      background: white;
      border-radius: 20px;
      padding: 48px;
      text-align: center;
      max-width: 400px;
      width: 100%;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    }
    
    .loading-state h2 {
      color: #1e3a8a;
      margin: 24px 0 12px;
      font-size: 1.5rem;
    }
    
    .loading-state p {
      color: #64748b;
      margin: 0;
    }
    
    .spinner {
      width: 50px;
      height: 50px;
      border: 4px solid #e2e8f0;
      border-top: 4px solid #3b82f6;
      border-radius: 50%;
      animation: spin 1s linear infinite;
      margin: 0 auto;
    }
    
    @keyframes spin {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }
    
    .error-state h2 {
      color: #dc2626;
      margin: 16px 0 12px;
      font-size: 1.5rem;
    }
    
    .error-state p {
      color: #64748b;
      margin: 0 0 24px;
    }
    
    .error-icon {
      font-size: 48px;
      color: #dc2626;
    }
    
    .btn-primary {
      background: linear-gradient(135deg, #3b82f6, #1e40af);
      color: white;
      border: none;
      padding: 12px 32px;
      border-radius: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 20px rgba(59, 130, 246, 0.4);
    }
  `]
})
export class FacebookCallbackComponent implements OnInit {
  error: string | null = null;

  constructor(
    private authService: AuthService,
    private router: Router,
    private route: ActivatedRoute
  ) {}

  ngOnInit(): void {
    // Get code and state from URL query params
    this.route.queryParams.subscribe(params => {
      const code = params['code'];
      const state = params['state'];
      const errorParam = params['error'];
      const errorDescription = params['error_description'];

      if (errorParam) {
        this.error = errorDescription || 'Facebook login was cancelled or failed.';
        return;
      }

      if (!code) {
        this.error = 'No authorization code received from Facebook.';
        return;
      }

      if (!state) {
        this.error = 'Invalid OAuth state - security check failed.';
        return;
      }

      this.handleCallback(code, state);
    });
  }

  handleCallback(code: string, state: string): void {
    try {
      this.authService.handleFacebookCallback(code, state).subscribe({
        next: (response) => {
          if (response.token && response.user) {
            // Navigate based on user role
            const role = response.user.role;
            if (role === 'admin') {
              this.router.navigate(['/admin-dashboard']);
            } else if (role === 'volunteer') {
              this.router.navigate(['/volunteer-dashboard']);
            } else {
              this.router.navigate(['/user-dashboard']);
            }
          } else {
            this.error = 'Invalid response from server.';
          }
        },
        error: (err) => {
          console.error('Facebook auth error:', err);
          this.error = err.error?.detail || err.message || 'Authentication failed. Please try again.';
        }
      });
    } catch (err: any) {
      this.error = err.message || 'Authentication failed. Please try again.';
    }
  }

  goToLogin(): void {
    this.router.navigate(['/login']);
  }
}
