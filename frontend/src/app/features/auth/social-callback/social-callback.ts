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

    console.log('Social callback - checking URL:', window.location.href);
    console.log('Hash:', window.location.hash);
    console.log('Search:', window.location.search);

    // Check for session_id in URL fragment (Emergent Auth uses hash fragment)
    const hash = window.location.hash;
    if (hash && hash.includes('session_id=')) {
      const sessionId = this.extractSessionId(hash);
      console.log('Extracted session_id:', sessionId);
      if (sessionId) {
        this.processEmergentAuth(sessionId);
        return;
      }
    }

    // Also check query params (some redirects use query params)
    const urlParams = new URLSearchParams(window.location.search);
    const sessionIdFromQuery = urlParams.get('session_id');
    if (sessionIdFromQuery) {
      console.log('Session ID from query params:', sessionIdFromQuery);
      this.processEmergentAuth(sessionIdFromQuery);
      return;
    }

    // Fallback: check query params for legacy token
    const token = urlParams.get('token');
    
    if (token) {
      this.processLegacyToken(token);
    } else {
      this.message = 'Social login failed. No authentication data received.';
      console.error('No session_id or token found in URL');
      setTimeout(() => this.router.navigate(['/login']), 2000);
    }
  }

  private extractSessionId(hash: string): string | null {
    const match = hash.match(/session_id=([^&]+)/);
    return match ? match[1] : null;
  }

  private processEmergentAuth(sessionId: string) {
    this.message = 'Verifying your Google account...';
    
    console.log('Calling backend with session_id:', sessionId);
    
    // Call backend to exchange session_id for user data
    this.http.post<any>(`${environment.apiUrl}/auth/google/callback`, { session_id: sessionId })
      .subscribe({
        next: (response) => {
          console.log('Backend response:', response);
          
          if (response.token && response.user) {
            // Store in localStorage FIRST
            localStorage.setItem('token', response.token);
            localStorage.setItem('user', JSON.stringify(response.user));
            
            console.log('Stored token and user in localStorage');
            console.log('Token:', localStorage.getItem('token'));
            
            // Update AuthService's BehaviorSubject
            this.authService.setUserFromSocialLogin(response.user);
            
            this.message = 'Signed in successfully! Redirecting...';
            
            // Redirect based on user role - use window.location for full page reload
            // This ensures guards re-check localStorage properly
            const role = response.user.role;
            const redirectUrl = role === 'admin' ? '/admin-dashboard' 
                              : role === 'volunteer' ? '/volunteer-dashboard' 
                              : '/user-dashboard';
            
            console.log('Redirecting to:', redirectUrl);
            
            // Use setTimeout and window.location to ensure full navigation
            setTimeout(() => {
              window.location.href = redirectUrl;
            }, 500);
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
          this.authService.setUserFromSocialLogin(response.user);
        }
        this.message = 'Signed in successfully. Redirecting...';
        setTimeout(() => {
          window.location.href = '/user-dashboard';
        }, 500);
      },
      error: () => {
        this.handleError('Token verification failed');
      },
    });
  }

  private handleError(errorMessage: string) {
    this.message = `Login failed: ${errorMessage}. Redirecting to login...`;
    console.error('Auth error:', errorMessage);
    setTimeout(() => this.router.navigate(['/login']), 2500);
  }
}
