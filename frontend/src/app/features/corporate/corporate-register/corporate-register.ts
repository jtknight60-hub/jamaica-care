import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';
import { Router, RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { CorporateService } from '../../../services/corporate.service';

@Component({
  selector: 'app-corporate-register',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './corporate-register.html',
  styleUrls: ['./corporate-register.css']
})
export class CorporateRegisterComponent {
  private corporateService = inject(CorporateService);
  private router = inject(Router);
  
  isSubmitting = false;
  successMessage = '';
  errorMessage = '';
  
  formData = {
    name: '',
    email: '',
    phone: '',
    website: '',
    industry: '',
    size: '',
    parish: '',
    address: '',
    description: ''
  };
  
  parishes = [
    'Kingston', 'St. Andrew', 'St. Thomas', 'Portland', 'St. Mary',
    'St. Ann', 'Trelawny', 'St. James', 'Hanover', 'Westmoreland',
    'St. Elizabeth', 'Manchester', 'Clarendon', 'St. Catherine'
  ];
  
  onSubmit(): void {
    if (!this.formData.name || !this.formData.email) return;
    
    this.isSubmitting = true;
    this.errorMessage = '';
    this.successMessage = '';
    
    this.corporateService.registerCompany(this.formData).subscribe({
      next: (res) => {
        this.isSubmitting = false;
        this.successMessage = res.message || 'Registration submitted successfully!';
        setTimeout(() => {
          this.router.navigate(['/corporate']);
        }, 2000);
      },
      error: (err) => {
        this.isSubmitting = false;
        this.errorMessage = err.error?.detail || 'Registration failed. Please try again.';
      }
    });
  }
}
