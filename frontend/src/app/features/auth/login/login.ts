import { CommonModule } from '@angular/common';
import { Component, ChangeDetectorRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { finalize, timeout, catchError } from 'rxjs/operators';
import { throwError } from 'rxjs';

import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-login',
  templateUrl: './login.html',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  styleUrls: ['./login.css'],
})
export class LoginComponent {
  credentials = {
    email: '',
    password: '',
  };

  errorMessage: string = '';
  isSubmitting = false;

  constructor(
    private authService: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef,
  ) {}

  login() {
    this.errorMessage = '';
    
    if (!this.credentials.email || !this.credentials.password) {
      this.errorMessage = 'Please enter both email and password.';
      return;
    }
    
    this.isSubmitting = true;
    this.authService
      .login(this.credentials)
      .pipe(
        timeout(15000),
        catchError((err) => {
          this.isSubmitting = false;
          
          if (err?.name === 'TimeoutError') {
            this.errorMessage = 'Login is taking too long. Please check the server and try again.';
          } else if (err.status === 404) {
            this.errorMessage = 'User not found. Please check your email address.';
          } else if (err.status === 401) {
            this.errorMessage = 'Invalid email or password.';
          } else if (err.status === 422) {
            this.errorMessage = 'Please enter a valid email and password.';
          } else {
            this.errorMessage = err.error?.message || err.error?.detail || 'Login failed. Please try again.';
          }
          
          this.cdr.detectChanges();
          return throwError(() => err);
        }),
        finalize(() => {
          this.isSubmitting = false;
          this.cdr.detectChanges();
        }),
      )
      .subscribe({
        next: (res: any) => {
          const role = res.user?.role;

          if (role === 'admin') {
            this.router.navigate(['/admin-dashboard']);
          } else if (role === 'volunteer') {
            this.router.navigate(['/volunteer-dashboard']);
          } else {
            this.router.navigate(['/user-dashboard']);
          }
        },
        error: () => {
          // Error already handled in catchError
        },
      });
  }

  // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
  loginWithGoogle() {
    const redirectUrl = window.location.origin + '/social-callback';
    window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
  }

  loginWithFacebook() {
    this.authService.socialLogin('facebook');
  }
}
