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

  // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
  socialLogin(provider: 'google' | 'facebook' | 'apple' | 'twitter'): void {
    if (provider === 'google') {
      const redirectUrl = window.location.origin + '/social-callback';
      window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
    } else if (provider === 'facebook') {
      // Facebook OAuth - redirect to Facebook authorization dialog
      const appId = '1418428369505882';
      const redirectUri = encodeURIComponent(window.location.origin + '/facebook-callback');
      const scope = encodeURIComponent('public_profile,email');
      const state = this.generateState(); // CSRF protection
      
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

  // Handle Facebook OAuth callback
  handleFacebookCallback(code: string, state: string): Observable<AuthResponse> {
    // Verify state to prevent CSRF
    const savedState = localStorage.getItem('fb_oauth_state');
    if (state !== savedState) {
      localStorage.removeItem('fb_oauth_state');
      throw new Error('Invalid OAuth state - possible CSRF attack');
    }
    localStorage.removeItem('fb_oauth_state');

    const redirectUri = window.location.origin + '/facebook-callback';
    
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
