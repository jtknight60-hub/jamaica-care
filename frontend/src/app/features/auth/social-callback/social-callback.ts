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
  debugInfo = '';
  private hasProcessed = false;
  private retryCount = 0;
  private maxRetries = 10;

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

    // Log initial state for debugging
    this.debugInfo = `URL: ${window.location.href}\nHash: ${window.location.hash}\nSearch: ${window.location.search}`;
    console.log('=== SOCIAL CALLBACK INIT ===');
    console.log('Full URL:', window.location.href);
    console.log('Hash:', window.location.hash);
    console.log('Search:', window.location.search);
    console.log('SessionStorage emergent_session_id:', sessionStorage.getItem('emergent_session_id'));

    // Try to process the callback
    this.tryProcessCallback();
  }

  private tryProcessCallback(): void {
    console.log('=== ATTEMPT', this.retryCount + 1, '===');

    // Check for session_id in URL fragment (Emergent Auth uses hash fragment)
    const fullUrl = window.location.href;
    const hash = window.location.hash;
    
    let sessionId: string | null = null;
    
    // Method 1: Check sessionStorage FIRST (set by main.ts before Angular routing)
    sessionId = sessionStorage.getItem('emergent_session_id');
    if (sessionId) {
      console.log('✓ Found session_id in sessionStorage:', sessionId);
      sessionStorage.removeItem('emergent_session_id');
      this.processEmergentAuth(sessionId);
      return;
    }
    
    // Method 2: Try to extract session_id from hash fragment
    sessionId = this.extractSessionIdFromHash(hash);
    if (sessionId) {
      console.log('✓ Found session_id in hash:', sessionId);
      this.processEmergentAuth(sessionId);
      return;
    }
    
    // Method 3: Try the full URL
    if (fullUrl.includes('session_id=')) {
      sessionId = this.extractSessionIdFromUrl(fullUrl);
      if (sessionId) {
        console.log('✓ Found session_id in URL:', sessionId);
        this.processEmergentAuth(sessionId);
        return;
      }
    }
    
    // Method 4: Check query params
    const urlParams = new URLSearchParams(window.location.search);
    sessionId = urlParams.get('session_id');
    if (sessionId) {
      console.log('✓ Found session_id in query params:', sessionId);
      this.processEmergentAuth(sessionId);
      return;
    }
    
    // Method 5: Check Angular route fragment
    const routeFragment = this.route.snapshot.fragment;
    if (routeFragment && routeFragment.includes('session_id=')) {
      const match = routeFragment.match(/session_id=([^&]+)/);
      if (match) {
        sessionId = match[1];
        console.log('✓ Found session_id in route fragment:', sessionId);
        this.processEmergentAuth(sessionId);
        return;
      }
    }

    // Check for legacy token
    const token = urlParams.get('token');
    if (token) {
      console.log('✓ Found legacy token');
      this.processLegacyToken(token);
      return;
    }

    // If no session_id found and we haven't maxed retries, wait and try again
    if (this.retryCount < this.maxRetries) {
      this.retryCount++;
      this.message = 'Processing authentication...';
      console.log('✗ No session_id found, retrying in 200ms...');
      setTimeout(() => this.tryProcessCallback(), 200);
      return;
    }

    // After all retries, fail gracefully
    this.message = 'Social login failed. No authentication data received.';
    console.error('=== FAILED after', this.maxRetries, 'attempts ===');
    console.error('Final URL:', window.location.href);
    console.error('Final Hash:', window.location.hash);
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
