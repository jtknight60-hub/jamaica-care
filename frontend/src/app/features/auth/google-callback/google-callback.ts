import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, ActivatedRoute } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../../services/auth.service';
import { environment } from '../../../environments/environment';

@Component({
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="callback-container" data-testid="google-callback-page">
      <div class="callback-card">
        <!-- Loading State -->
        <div *ngIf="isLoading && !showRoleSelection && !error" class="loading-state">
          <div class="spinner"></div>
          <h2>Signing in with Google...</h2>
          <p>Please wait while we complete your authentication.</p>
        </div>
        
        <!-- Role Selection for New Users -->
        <div *ngIf="showRoleSelection" class="role-selection">
          <div class="welcome-icon">
            <i class="fas fa-user-plus"></i>
          </div>
          <h2>Welcome to Jamaica Care!</h2>
          <p class="text-muted mb-4">How would you like to use the platform?</p>
          
          <div class="role-options">
            <button 
              class="role-btn" 
              [class.selected]="selectedRole === 'user'"
              (click)="selectedRole = 'user'"
              data-testid="role-user-btn"
            >
              <i class="fas fa-hand-holding-heart"></i>
              <span class="role-title">I Need Help</span>
              <span class="role-desc">Request assistance from volunteers</span>
            </button>
            
            <button 
              class="role-btn" 
              [class.selected]="selectedRole === 'volunteer'"
              (click)="selectedRole = 'volunteer'"
              data-testid="role-volunteer-btn"
            >
              <i class="fas fa-hands-helping"></i>
              <span class="role-title">I Want to Help</span>
              <span class="role-desc">Volunteer to assist others</span>
            </button>
          </div>
          
          <button 
            class="btn btn-primary w-100 mt-4" 
            [disabled]="!selectedRole || isSubmitting"
            (click)="completeRegistration()"
            data-testid="complete-registration-btn"
          >
            <span *ngIf="!isSubmitting">Continue</span>
            <span *ngIf="isSubmitting">
              <i class="fas fa-spinner fa-spin me-2"></i>Setting up your account...
            </span>
          </button>
        </div>
        
        <!-- Error State -->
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
      max-width: 450px;
      width: 100%;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
    }
    
    .loading-state h2, .role-selection h2 {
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
      border-top: 4px solid #4285f4;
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
    
    .welcome-icon {
      font-size: 48px;
      color: #3b82f6;
      margin-bottom: 16px;
    }
    
    .role-options {
      display: flex;
      flex-direction: column;
      gap: 16px;
      margin-top: 24px;
    }
    
    .role-btn {
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 20px;
      border: 2px solid #e2e8f0;
      border-radius: 16px;
      background: white;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    
    .role-btn:hover {
      border-color: #3b82f6;
      background: #f8fafc;
    }
    
    .role-btn.selected {
      border-color: #3b82f6;
      background: #eff6ff;
    }
    
    .role-btn i {
      font-size: 32px;
      color: #3b82f6;
      margin-bottom: 8px;
    }
    
    .role-title {
      font-weight: 600;
      font-size: 1.1rem;
      color: #1e3a8a;
    }
    
    .role-desc {
      font-size: 0.875rem;
      color: #64748b;
      margin-top: 4px;
    }
    
    .btn-primary {
      background: linear-gradient(135deg, #3b82f6, #1e40af);
      color: white;
      border: none;
      padding: 14px 32px;
      border-radius: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .btn-primary:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 8px 20px rgba(59, 130, 246, 0.4);
    }
    
    .btn-primary:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  `]
})
export class GoogleCallbackComponent implements OnInit {
  error: string | null = null;
  isLoading = true;
  showRoleSelection = false;
  selectedRole: 'user' | 'volunteer' | null = null;
  isSubmitting = false;
  
  private authCode: string | null = null;
  private authState: string | null = null;
  private tempUserData: any = null;

  constructor(
    private authService: AuthService,
    private router: Router,
    private route: ActivatedRoute,
    private http: HttpClient
  ) {}

  ngOnInit(): void {
    this.route.queryParams.subscribe(params => {
      const code = params['code'];
      const state = params['state'];
      const errorParam = params['error'];
      const errorDescription = params['error_description'];

      if (errorParam) {
        this.error = errorDescription || 'Google login was cancelled or failed.';
        this.isLoading = false;
        return;
      }

      if (!code) {
        this.error = 'No authorization code received from Google.';
        this.isLoading = false;
        return;
      }

      if (!state) {
        this.error = 'Invalid OAuth state - security check failed.';
        this.isLoading = false;
        return;
      }

      this.authCode = code;
      this.authState = state;
      this.handleCallback(code, state);
    });
  }

  handleCallback(code: string, state: string): void {
    try {
      this.authService.handleGoogleCallback(code, state).subscribe({
        next: (response) => {
          if (response.token && response.user) {
            // Check if this is a new user (no role assigned or default 'user')
            // We'll show role selection for all social logins to let them choose
            const user = response.user as any;
            if (user.provider === 'google' && !localStorage.getItem('role_selected_' + user.id)) {
              this.tempUserData = response;
              this.showRoleSelection = true;
              this.isLoading = false;
            } else {
              this.completeLogin(response);
            }
          } else {
            this.error = 'Invalid response from server.';
            this.isLoading = false;
          }
        },
        error: (err) => {
          console.error('Google auth error:', err);
          this.error = err.error?.detail || err.message || 'Authentication failed. Please try again.';
          this.isLoading = false;
        }
      });
    } catch (err: any) {
      this.error = err.message || 'Authentication failed. Please try again.';
      this.isLoading = false;
    }
  }

  completeRegistration(): void {
    if (!this.selectedRole || !this.tempUserData) return;
    
    this.isSubmitting = true;
    
    // Update the user's role via API
    const apiUrl = environment.apiUrl;
    this.http.put(`${apiUrl}/users/${this.tempUserData.user.id}/role`, {
      role: this.selectedRole
    }, {
      headers: { Authorization: `Bearer ${this.tempUserData.token}` }
    }).subscribe({
      next: () => {
        // Mark that this user has selected their role
        localStorage.setItem('role_selected_' + this.tempUserData.user.id, 'true');
        
        // Update the user object with new role
        this.tempUserData.user.role = this.selectedRole;
        this.completeLogin(this.tempUserData);
      },
      error: (err) => {
        console.error('Failed to update role:', err);
        // Even if role update fails, let them proceed with default role
        this.completeLogin(this.tempUserData);
      }
    });
  }

  completeLogin(response: any): void {
    localStorage.setItem('token', response.token);
    localStorage.setItem('user', JSON.stringify(response.user));
    
    // Navigate based on user role
    const role = response.user.role;
    if (role === 'admin') {
      this.router.navigate(['/admin-dashboard']);
    } else if (role === 'volunteer') {
      this.router.navigate(['/volunteer-dashboard']);
    } else {
      this.router.navigate(['/user-dashboard']);
    }
  }

  goToLogin(): void {
    this.router.navigate(['/login']);
  }
}
