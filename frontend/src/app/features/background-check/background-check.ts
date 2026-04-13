import { CommonModule, DatePipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { environment } from '../../environments/environment';
import { ToastrService } from 'ngx-toastr';

interface BackgroundCheckData {
  government_id_uploaded: boolean;
  police_record_uploaded: boolean;
  reference_1_name: string | null;
  reference_2_name: string | null;
  submitted_at: string | null;
  completed_at: string | null;
}

@Component({
  selector: 'app-background-check',
  templateUrl: './background-check.html',
  standalone: true,
  imports: [CommonModule, FormsModule, DatePipe],
  styleUrls: ['./background-check.css']
})
export class BackgroundCheckComponent implements OnInit {
  private http = inject(HttpClient);
  private toastr = inject(ToastrService);
  
  status = 'not_started';
  data: BackgroundCheckData | null = null;
  isLoading = true;
  isSubmitting = false;
  
  form = {
    government_id_uploaded: false,
    police_record_uploaded: false,
    reference_1_name: '',
    reference_1_phone: '',
    reference_2_name: '',
    reference_2_phone: ''
  };
  
  ngOnInit(): void {
    this.loadStatus();
  }
  
  loadStatus(): void {
    this.http.get<{ status: string; data: BackgroundCheckData | null }>(`${environment.apiUrl}/volunteer/background-check`)
      .subscribe({
        next: (res) => {
          this.status = res.status;
          this.data = res.data;
          if (res.data) {
            this.form.government_id_uploaded = res.data.government_id_uploaded;
            this.form.police_record_uploaded = res.data.police_record_uploaded;
            this.form.reference_1_name = res.data.reference_1_name || '';
            this.form.reference_2_name = res.data.reference_2_name || '';
          }
          this.isLoading = false;
        },
        error: () => {
          this.isLoading = false;
        }
      });
  }
  
  onFileUpload(type: 'government_id' | 'police_record'): void {
    // In a real app, this would upload to cloud storage
    // For now, we just mark it as uploaded
    if (type === 'government_id') {
      this.form.government_id_uploaded = true;
    } else {
      this.form.police_record_uploaded = true;
    }
    this.toastr.success(`${type === 'government_id' ? 'Government ID' : 'Police Record'} uploaded`);
  }
  
  submitApplication(): void {
    if (!this.form.government_id_uploaded || !this.form.police_record_uploaded) {
      this.toastr.error('Please upload both documents');
      return;
    }
    
    if (!this.form.reference_1_name || !this.form.reference_2_name) {
      this.toastr.error('Please provide both references');
      return;
    }
    
    this.isSubmitting = true;
    
    this.http.post<{ success: boolean; status: string }>(`${environment.apiUrl}/volunteer/background-check`, this.form)
      .subscribe({
        next: (res) => {
          if (res.success) {
            this.status = res.status;
            this.toastr.success('Background check application submitted!');
            // Reload to show updated status
            this.loadStatus();
          }
          this.isSubmitting = false;
        },
        error: () => {
          this.isSubmitting = false;
          this.toastr.error('Failed to submit application');
        }
      });
  }
  
  getStatusBadgeClass(): string {
    switch (this.status) {
      case 'approved': return 'bg-success';
      case 'rejected': return 'bg-danger';
      case 'pending': return 'bg-warning';
      case 'in_progress': return 'bg-info';
      default: return 'bg-secondary';
    }
  }
  
  getStatusText(): string {
    switch (this.status) {
      case 'approved': return 'Approved - You are verified!';
      case 'rejected': return 'Rejected - Please contact support';
      case 'pending': return 'Under Review';
      case 'in_progress': return 'Being Processed';
      default: return 'Not Started';
    }
  }
}
