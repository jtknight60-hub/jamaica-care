import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { finalize, timeout } from 'rxjs/operators';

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
  ) {}

  login() {
    this.errorMessage = '';
    this.isSubmitting = true;
    this.authService
      .login(this.credentials)
      .pipe(
        timeout(15000),
        finalize(() => {
          this.isSubmitting = false;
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
        error: (err) => {
          if (err?.name === 'TimeoutError') {
            this.errorMessage =
              'Login is taking too long. Please check the server and try again.';
            return;
          }
          this.errorMessage = err.error?.message || err.error?.detail || 'Login failed';
        },
      });
  }

  // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
  loginWithGoogle() {
    const redirectUrl = window.location.origin + '/social-callback';
    window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
  }
}
