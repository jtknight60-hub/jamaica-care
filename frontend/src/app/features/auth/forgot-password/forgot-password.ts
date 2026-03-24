import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';

import { AuthService } from '../../../services/auth.service';

@Component({
  selector: 'app-forgot-password',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  templateUrl: './forgot-password.html',
  styleUrls: ['./forgot-password.css'],
})
export class ForgotPasswordComponent {
  email = '';
  phone = '';
  message = '';
  error = '';
  isSubmitting = false;

  constructor(
    private authService: AuthService,
    private router: Router,
  ) {}

  submit(): void {
    this.message = '';
    this.error = '';
    if (!this.email || !this.phone) {
      this.error = 'Email and phone number are required.';
      return;
    }
    this.isSubmitting = true;
    this.authService.forgotPassword(this.email, this.phone).subscribe({
      next: (res) => {
        this.message = res.message || 'Verification sent. Check your email.';
        this.isSubmitting = false;
        setTimeout(() => this.router.navigate(['/login']), 2000);
      },
      error: (err) => {
        this.error = err.error?.message || 'Unable to send verification email.';
        this.isSubmitting = false;
      },
    });
  }
}
