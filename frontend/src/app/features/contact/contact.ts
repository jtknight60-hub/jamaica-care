import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component } from '@angular/core';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { finalize } from 'rxjs/operators';

import { environment } from '../../environments/environment';

@Component({
  selector: 'app-contact',
  standalone: true,
  imports: [CommonModule, FormsModule, ReactiveFormsModule],
  templateUrl: './contact.html',
  styleUrls: ['./contact.css'],
})
export class ContactComponent {
  contact = {
    name: '',
    email: '',
    subject: '',
    message: '',
  };

  submitted = false;
  loading = false;
  errorMessage = '';

  constructor(private http: HttpClient) {}

  onSubmit() {
    this.loading = true;
    this.errorMessage = '';

    this.http
      .post(`${environment.apiUrl}/contact`, this.contact)
      .pipe(finalize(() => (this.loading = false)))
      .subscribe({
        next: () => {
          this.submitted = true;

          this.contact = {
            name: '',
            email: '',
            subject: '',
            message: '',
          };

          setTimeout(() => {
            this.submitted = false;
          }, 5000);
        },
        error: () => {
          this.errorMessage = 'Failed to send message. Please try again.';
        },
      });
  }
}
