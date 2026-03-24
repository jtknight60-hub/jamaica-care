import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { Router, RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-social-callback',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './social-callback.html',
  styleUrls: ['./social-callback.css'],
})
export class SocialCallbackComponent implements OnInit {
  message = 'Signing you in...';
  private hasProcessed = false;

  constructor(
    private authService: AuthService,
    private router: Router,
    private http: HttpClient,
  ) {}

  ngOnInit(): void {
    // Prevent double processing (especially in StrictMode)
    if (this.hasProcessed) return;
    this.hasProcessed = true;

    // Check for session_id in URL fragment (Emergent Auth uses hash fragment)
    const hash = window.location.hash;
    if (hash && hash.includes('session_id=')) {
      const sessionId = this.extractSessionId(hash);
      if (sessionId) {
        this.processEmergentAuth(sessionId);
        return;
      }
    }

    // Fallback: check query params for legacy token
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token');
    
    if (token) {
      this.processLegacyToken(token);
    } else {
      this.message = 'Social login failed. No authentication data received.';
      setTimeout(() => this.router.navigate(['/login']), 2000);
    }
  }

  private extractSessionId(hash: string): string | null {
    const match = hash.match(/session_id=([^&]+)/);
    return match ? match[1] : null;
  }

  private processEmergentAuth(sessionId: string) {
    this.message = 'Verifying your Google account...';
    
    // Call backend to exchange session_id for user data
    this.http.post<any>(`${environment.apiUrl}/auth/google/callback`, { session_id: sessionId })
      .subscribe({
        next: (response) => {
          if (response.token && response.user) {
            // Store in localStorage
            localStorage.setItem('token', response.token);
            localStorage.setItem('user', JSON.stringify(response.user));
            
            // CRITICAL: Update AuthService's BehaviorSubject so guards recognize the login
            this.authService.setUserFromSocialLogin(response.user);
            
            this.message = 'Signed in successfully! Redirecting...';
            
            // Redirect based on user role
            const role = response.user.role;
            setTimeout(() => {
              if (role === 'admin') {
                this.router.navigate(['/admin-dashboard']);
              } else if (role === 'volunteer') {
                this.router.navigate(['/volunteer-dashboard']);
              } else {
                this.router.navigate(['/user-dashboard']);
              }
            }, 1000);
          } else {
            this.handleError('Invalid response from server');
          }
        },
        error: (err) => {
          console.error('Google auth error:', err);
          this.handleError(err.error?.detail || 'Authentication failed');
        }
      });
  }

  private processLegacyToken(token: string) {
    localStorage.setItem('token', token);
    this.authService.verifyToken().subscribe({
      next: (response) => {
        if (response?.user) {
          localStorage.setItem('user', JSON.stringify(response.user));
        }
        this.message = 'Signed in successfully. Redirecting...';
        setTimeout(() => this.router.navigate(['/user-dashboard']), 1200);
      },
      error: () => {
        this.handleError('Token verification failed');
      },
    });
  }

  private handleError(errorMessage: string) {
    this.message = `Login failed: ${errorMessage}. Redirecting to login...`;
    setTimeout(() => this.router.navigate(['/login']), 2500);
  }
}
