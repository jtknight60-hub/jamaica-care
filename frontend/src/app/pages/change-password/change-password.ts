import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-change-password',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  template: `
    <section class="page-shell">
      <div class="container" style="max-width: 500px;">
        <div class="panel">
          <div class="d-flex align-items-center mb-4">
            <a routerLink="/profile" class="btn btn-link text-muted p-0 me-3">
              <i class="fas fa-arrow-left"></i>
            </a>
            <h2 class="section-title mb-0">Change Password</h2>
          </div>

          <form (ngSubmit)="changePassword()" #passwordForm="ngForm">
            <div class="mb-3">
              <label class="form-label">Current Password</label>
              <div class="input-group">
                <input 
                  [type]="showCurrentPassword ? 'text' : 'password'" 
                  class="form-control"
                  [(ngModel)]="form.currentPassword"
                  name="currentPassword"
                  required
                  data-testid="current-password-input"
                />
                <button type="button" class="btn btn-outline-secondary" (click)="showCurrentPassword = !showCurrentPassword">
                  <i class="fas" [ngClass]="showCurrentPassword ? 'fa-eye-slash' : 'fa-eye'"></i>
                </button>
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label">New Password</label>
              <div class="input-group">
                <input 
                  [type]="showNewPassword ? 'text' : 'password'" 
                  class="form-control"
                  [(ngModel)]="form.newPassword"
                  name="newPassword"
                  required
                  minlength="8"
                  data-testid="new-password-input"
                />
                <button type="button" class="btn btn-outline-secondary" (click)="showNewPassword = !showNewPassword">
                  <i class="fas" [ngClass]="showNewPassword ? 'fa-eye-slash' : 'fa-eye'"></i>
                </button>
              </div>
              <small class="text-muted">
                Min 8 characters, uppercase, lowercase, number, and special character
              </small>
            </div>

            <div class="mb-4">
              <label class="form-label">Confirm New Password</label>
              <input 
                [type]="showNewPassword ? 'text' : 'password'" 
                class="form-control"
                [(ngModel)]="form.confirmPassword"
                name="confirmPassword"
                required
                data-testid="confirm-password-input"
              />
              <div *ngIf="form.newPassword && form.confirmPassword && form.newPassword !== form.confirmPassword" 
                   class="text-danger small mt-1">
                Passwords do not match
              </div>
            </div>

            <div *ngIf="errorMessage" class="alert alert-danger mb-3">
              <i class="fas fa-exclamation-circle me-2"></i>{{ errorMessage }}
            </div>

            <div *ngIf="successMessage" class="alert alert-success mb-3">
              <i class="fas fa-check-circle me-2"></i>{{ successMessage }}
            </div>

            <button 
              type="submit" 
              class="btn btn-primary w-100"
              [disabled]="!passwordForm.valid || form.newPassword !== form.confirmPassword || isSubmitting"
              data-testid="change-password-btn">
              <span *ngIf="isSubmitting" class="spinner-border spinner-border-sm me-2"></span>
              {{ isSubmitting ? 'Changing...' : 'Change Password' }}
            </button>
          </form>
        </div>
      </div>
    </section>
  `,
  styles: [`
    .panel {
      background: white;
      border-radius: 16px;
      padding: 2rem;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    
    .section-title {
      font-weight: 700;
      color: #1e293b;
    }

    .form-label {
      font-weight: 600;
      color: #374151;
    }

    .form-control {
      border-radius: 8px;
      padding: 0.75rem 1rem;
    }

    .btn-primary {
      padding: 0.75rem;
      border-radius: 8px;
      font-weight: 600;
    }
  `]
})
export class ChangePasswordComponent {
  form = {
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  };

  showCurrentPassword = false;
  showNewPassword = false;
  isSubmitting = false;
  errorMessage = '';
  successMessage = '';

  constructor(
    private http: HttpClient,
    private toastr: ToastrService
  ) {}

  changePassword() {
    if (this.form.newPassword !== this.form.confirmPassword) {
      this.errorMessage = 'Passwords do not match';
      return;
    }

    this.isSubmitting = true;
    this.errorMessage = '';
    this.successMessage = '';

    this.http.post(`${environment.apiUrl}/auth/change-password`, {
      current_password: this.form.currentPassword,
      new_password: this.form.newPassword
    }).subscribe({
      next: () => {
        this.successMessage = 'Password changed successfully!';
        this.toastr.success('Password changed successfully!');
        this.form = { currentPassword: '', newPassword: '', confirmPassword: '' };
        this.isSubmitting = false;
      },
      error: (err) => {
        this.errorMessage = err.error?.detail || 'Failed to change password';
        this.isSubmitting = false;
      }
    });
  }
}
