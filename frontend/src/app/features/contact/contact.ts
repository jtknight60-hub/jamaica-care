import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, ChangeDetectorRef, inject } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { TranslationService } from '../../services/translation.service';

import { environment } from '../../environments/environment';

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './contact.html',
  styleUrls: ['./contact.css'],
})
export class ContactComponent {
  public translationService = inject(TranslationService);
  contact = {
    name: '',
    email: '',
    subject: '',
    message: '',
  };

  submitted = false;
  loading = false;
  errorMessage = '';

  constructor(
    private http: HttpClient,
    private cdr: ChangeDetectorRef
  ) {}

  onSubmit() {
    if (this.loading) return;
    
    this.loading = true;
    this.errorMessage = '';
    this.submitted = false;
    this.cdr.detectChanges();

    this.http
      .post<{success: boolean; message: string}>(`${environment.apiUrl}/contact`, this.contact)
      .subscribe({
        next: (response) => {
          console.log('Contact form response:', response);
          this.loading = false;
          this.submitted = true;

          // Clear form
          this.contact = {
            name: '',
            email: '',
            subject: '',
            message: '',
          };
          
          // Force change detection
          this.cdr.detectChanges();

          // Hide success message after 8 seconds
          setTimeout(() => {
            this.submitted = false;
            this.cdr.detectChanges();
          }, 8000);
        },
        error: (err) => {
          console.error('Contact form error:', err);
          this.loading = false;
          this.errorMessage = 'Failed to send message. Please try again.';
          this.cdr.detectChanges();
        },
      });
  }
}
