import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { Router, RouterModule, ActivatedRoute } from '@angular/router';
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
  private retryCount = 0;
  private maxRetries = 5;

  constructor(
    private authService: AuthService,
    private router: Router,
    private route: ActivatedRoute,
    private http: HttpClient,
  ) {}

  ngOnInit(): void {
    // Prevent double processing
    if (this.hasProcessed) return;
    this.hasProcessed = true;

    // Try to process the callback
    this.tryProcessCallback();
  }

  private tryProcessCallback(): void {
    console.log('Social callback attempt', this.retryCount + 1, '- URL:', window.location.href);
    console.log('Hash:', window.location.hash);
    console.log('Search:', window.location.search);

    // Check for session_id in URL fragment (Emergent Auth uses hash fragment)
    const fullUrl = window.location.href;
    const hash = window.location.hash;
    
    // Try to extract session_id from hash fragment
    let sessionId = this.extractSessionIdFromHash(hash);
    
    // If not in hash, try the full URL (sometimes #session_id appears differently)
    if (!sessionId && fullUrl.includes('session_id=')) {
      sessionId = this.extractSessionIdFromUrl(fullUrl);
    }
    
    // Also check query params
    if (!sessionId) {
      const urlParams = new URLSearchParams(window.location.search);
      sessionId = urlParams.get('session_id');
    }
    
    // Check sessionStorage (preserved from main.ts before Angular routing)
    if (!sessionId) {
      sessionId = sessionStorage.getItem('emergent_session_id');
      if (sessionId) {
        console.log('Retrieved session_id from sessionStorage:', sessionId);
        sessionStorage.removeItem('emergent_session_id'); // Clear after use
      }
    }
    
    // Check route fragment (Angular might parse it)
    if (!sessionId) {
      this.route.fragment.subscribe(fragment => {
        if (fragment && fragment.includes('session_id=')) {
          const match = fragment.match(/session_id=([^&]+)/);
          if (match) {
            console.log('Got session_id from route fragment:', match[1]);
            this.processEmergentAuth(match[1]);
          }
        }
      });
    }

    if (sessionId) {
      console.log('Found session_id:', sessionId);
      this.processEmergentAuth(sessionId);
      return;
    }

    // Check for legacy token
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token');
    if (token) {
      this.processLegacyToken(token);
      return;
    }

    // If no session_id found and we haven't maxed retries, wait and try again
    // This handles the case where the hash isn't immediately available
    if (this.retryCount < this.maxRetries) {
      this.retryCount++;
      this.message = 'Processing authentication...';
      setTimeout(() => this.tryProcessCallback(), 300);
      return;
    }

    // After all retries, fail gracefully
    this.message = 'Social login failed. No authentication data received.';
    console.error('No session_id or token found in URL after', this.maxRetries, 'attempts');
    console.error('Final URL state:', window.location.href);
    setTimeout(() => this.router.navigate(['/login']), 2500);
  }

  private extractSessionIdFromHash(hash: string): string | null {
    if (!hash) return null;
    const match = hash.match(/session_id=([^&]+)/);
    return match ? match[1] : null;
  }

  private extractSessionIdFromUrl(url: string): string | null {
    // Handle URLs like /social-callback#session_id=xxx or /social-callback?session_id=xxx
    const hashIndex = url.indexOf('#');
    if (hashIndex !== -1) {
      const hashPart = url.substring(hashIndex + 1);
      const match = hashPart.match(/session_id=([^&]+)/);
      if (match) return match[1];
    }
    
    // Check query string
    const searchMatch = url.match(/[?&]session_id=([^&#]+)/);
    return searchMatch ? searchMatch[1] : null;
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
            console.log('Token exists:', !!localStorage.getItem('token'));
            
            // Update AuthService's BehaviorSubject
            this.authService.setUserFromSocialLogin(response.user);
            
            this.message = 'Signed in successfully! Redirecting...';
            
            // Redirect based on user role
            const role = response.user.role;
            const redirectUrl = role === 'admin' ? '/admin-dashboard' 
                              : role === 'volunteer' ? '/volunteer-dashboard' 
                              : '/user-dashboard';
            
            console.log('Redirecting to:', redirectUrl);
            
            // Use window.location.href for full page reload to ensure guards work
            setTimeout(() => {
              window.location.href = redirectUrl;
            }, 800);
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
        }, 800);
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
