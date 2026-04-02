import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { BehaviorSubject,Observable } from 'rxjs';
import { tap } from 'rxjs/operators';

import { environment } from '../environments/environment';

export interface User {
  id: string;
  name: string;
  email: string;
  role: 'user' | 'volunteer' | 'admin';
  isActive?: boolean;
  is_verified?: boolean;
  is_premium?: boolean;
  avatar_url?: string;
  parish?: string;
  provider?: string;
  provider_id?: string;
}

export interface AuthResponse {
  token: string;
  user: User;
  message?: string;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private apiUrl = `${environment.apiUrl}/auth`;
  private userSubject = new BehaviorSubject<User | null>(this.getStoredUser());
  public user$ = this.userSubject.asObservable();

  constructor(private http: HttpClient) {}

  private getStoredUser(): User | null {
    try {
      const userStr = localStorage.getItem('user');
      return userStr ? JSON.parse(userStr) : null;
    } catch {
      return null;
    }
  }

  get user(): User | null {
    return this.userSubject.value;
  }

  login(credentials: { email: string; password: string }): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.apiUrl}/login`, credentials).pipe(
      tap((response) => {
        if (response.token && response.user) {
          localStorage.setItem('token', response.token);
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      }),
    );
  }

  register(data: any): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.apiUrl}/register`, data).pipe(
      tap((response) => {
        if (response.token && response.user) {
          localStorage.setItem('token', response.token);
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      }),
    );
  }

  verifyToken(): Observable<{ status: string; user: User }> {
    return this.http.get<{ status: string; user: User }>(`${this.apiUrl}/verify`).pipe(
      tap((response) => {
        if (response.user) {
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      }),
    );
  }

  logout(): void {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    this.userSubject.next(null);
  }

  isLoggedIn(): boolean {
    return !!localStorage.getItem('token');
  }

  isAdmin(): boolean {
    const user = this.userSubject.value;
    return user?.role === 'admin';
  }

  getRole(): User['role'] | null {
    return this.userSubject.value?.role || null;
  }

  getToken(): string | null {
    return localStorage.getItem('token');
  }
  
  /**
   * Check if token is about to expire (within 1 day)
   */
  isTokenExpiringSoon(): boolean {
    const token = this.getToken();
    if (!token) return false;
    
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const exp = payload.exp * 1000; // Convert to milliseconds
      const oneDayFromNow = Date.now() + (24 * 60 * 60 * 1000);
      return exp < oneDayFromNow;
    } catch {
      return true; // If we can't parse, assume it needs refresh
    }
  }
  
  /**
   * Check if token is expired
   */
  isTokenExpired(): boolean {
    const token = this.getToken();
    if (!token) return true;
    
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const exp = payload.exp * 1000;
      return Date.now() > exp;
    } catch {
      return true;
    }
  }
  
  /**
   * Refresh the authentication token
   */
  refreshToken(): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.apiUrl}/refresh`, {}).pipe(
      tap((response) => {
        if (response.token && response.user) {
          localStorage.setItem('token', response.token);
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      })
    );
  }
  
  /**
   * Auto refresh token if expiring soon
   */
  autoRefreshIfNeeded(): void {
    if (this.isLoggedIn() && this.isTokenExpiringSoon() && !this.isTokenExpired()) {
      this.refreshToken().subscribe({
        next: () => console.log('Token refreshed successfully'),
        error: (err) => console.warn('Token refresh failed:', err)
      });
    }
  }

  getAuthHeaders(): HttpHeaders {
    const token = this.getToken();
    return new HttpHeaders({
      'Content-Type': 'application/json',
      Authorization: token ? `Bearer ${token}` : '',
    });
  }

  getUser(): User | null {
    return this.userSubject.value;
  }

  setUser(user: any): void {
    // Update the user subject and local storage
    const currentUser = this.userSubject.value;
    if (currentUser) {
      const updatedUser = { ...currentUser, ...user };
      this.userSubject.next(updatedUser);
      localStorage.setItem('user', JSON.stringify(updatedUser));
    }
  }

  // Method to set user from social login (when there's no existing user in BehaviorSubject)
  setUserFromSocialLogin(user: User): void {
    this.userSubject.next(user);
    localStorage.setItem('user', JSON.stringify(user));
  }

  // Direct OAuth - No Emergent Auth
  socialLogin(provider: 'google' | 'facebook' | 'apple' | 'twitter'): void {
    if (provider === 'google') {
      // Direct Google OAuth - client ID from environment
      const clientId = environment.googleClientId;
      // Use dynamic origin for redirect - works across all environments
      const redirectUri = encodeURIComponent(`${window.location.origin}/google-callback`);
      const scope = encodeURIComponent('openid email profile');
      const state = this.generateState();
      
      // Store state for CSRF protection
      localStorage.setItem('google_oauth_state', state);
      
      const authUrl = `https://accounts.google.com/o/oauth2/v2/auth?` +
        `client_id=${clientId}&` +
        `redirect_uri=${redirectUri}&` +
        `scope=${scope}&` +
        `state=${state}&` +
        `response_type=code&` +
        `access_type=offline&` +
        `prompt=select_account`;
      
      window.location.href = authUrl;
    } else if (provider === 'facebook') {
      // Direct Facebook OAuth - app ID from environment
      const appId = environment.facebookAppId;
      // Use dynamic origin for redirect - works across all environments
      const redirectUri = encodeURIComponent(`${window.location.origin}/facebook-callback`);
      const scope = encodeURIComponent('public_profile,email');
      const state = this.generateState();
      
      // Store state for verification
      localStorage.setItem('fb_oauth_state', state);
      
      const authUrl = `https://www.facebook.com/v20.0/dialog/oauth?` +
        `client_id=${appId}&` +
        `redirect_uri=${redirectUri}&` +
        `scope=${scope}&` +
        `state=${state}&` +
        `response_type=code`;
      
      window.location.href = authUrl;
    } else {
      console.warn(`Provider ${provider} is not supported`);
    }
  }

  // Generate random state for CSRF protection
  private generateState(): string {
    const array = new Uint8Array(16);
    crypto.getRandomValues(array);
    return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
  }

  // Handle Google OAuth callback
  handleGoogleCallback(code: string, state: string): Observable<AuthResponse> {
    // Verify state to prevent CSRF
    const savedState = localStorage.getItem('google_oauth_state');
    if (state !== savedState) {
      localStorage.removeItem('google_oauth_state');
      throw new Error('Invalid OAuth state - possible CSRF attack');
    }
    localStorage.removeItem('google_oauth_state');

    // Use dynamic origin for redirect URI (must match what was sent to Google)
    const redirectUri = `${window.location.origin}/google-callback`;
    
    return this.http.post<AuthResponse>(`${this.apiUrl}/google/callback`, {
      code,
      redirect_uri: redirectUri
    }).pipe(
      tap((response) => {
        if (response.token && response.user) {
          localStorage.setItem('token', response.token);
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      })
    );
  }

  // Handle Facebook OAuth callback
  handleFacebookCallback(code: string, state: string): Observable<AuthResponse> {
    // Verify state to prevent CSRF
    const savedState = localStorage.getItem('fb_oauth_state');
    if (state !== savedState) {
      localStorage.removeItem('fb_oauth_state');
      throw new Error('Invalid OAuth state - possible CSRF attack');
    }
    localStorage.removeItem('fb_oauth_state');

    // Use dynamic origin for redirect URI (must match what was sent to Facebook)
    const redirectUri = `${window.location.origin}/facebook-callback`;
    
    return this.http.post<AuthResponse>(`${this.apiUrl}/facebook/callback`, {
      code,
      redirect_uri: redirectUri
    }).pipe(
      tap((response) => {
        if (response.token && response.user) {
          localStorage.setItem('token', response.token);
          localStorage.setItem('user', JSON.stringify(response.user));
          this.userSubject.next(response.user);
        }
      })
    );
  }

  forgotPassword(email: string, phone: string): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(`${this.apiUrl}/forgotpassword`, {
      email,
      phone,
    });
  }
}
