import { CommonModule } from '@angular/common';
import { Component, ChangeDetectorRef, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { finalize, timeout, catchError } from 'rxjs/operators';
import { throwError } from 'rxjs';

import { AuthService } from '../../../services/auth.service';
import { TranslationService } from '../../../services/translation.service';

@Component({
  selector: 'app-login',
  templateUrl: './login.html',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  styleUrls: ['./login.css'],
})
export class LoginComponent {
  public translationService = inject(TranslationService);
  credentials = {
    email: '',
    password: '',
  };

  errorMessage: string = '';
  isSubmitting = false;
  isAccountLocked = false;

  constructor(
    private authService: AuthService,
    private router: Router,
    private cdr: ChangeDetectorRef,
  ) {}

  login() {
    this.errorMessage = '';
    this.isAccountLocked = false;
    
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
            // Show remaining attempts from backend response
            this.errorMessage = err.error?.detail || 'Invalid email or password.';
          } else if (err.status === 423) {
            // Account locked
            this.isAccountLocked = true;
            this.errorMessage = err.error?.detail || 'Account is locked. Please reset your password to unlock.';
          } else if (err.status === 422) {
            this.errorMessage = 'Please enter a valid email and password.';
          } else if (err.status === 429) {
            this.errorMessage = 'Too many failed attempts. Please try again in 5 minutes.';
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

  // Direct Google OAuth - No Emergent Auth
  loginWithGoogle() {
    this.authService.socialLogin('google');
  }

  loginWithFacebook() {
    this.authService.socialLogin('facebook');
  }
}
