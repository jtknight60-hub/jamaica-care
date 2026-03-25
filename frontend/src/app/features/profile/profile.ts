import { CommonModule } from '@angular/common';
import { Component, OnInit, ViewChild, ElementRef } from '@angular/core';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

import { AuthService, User } from '../../services/auth.service';
import { environment } from '../../environments/environment';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './profile.html',
  styleUrls: ['./profile.css'],
})
export class ProfileComponent implements OnInit {
  @ViewChild('fileInput') fileInput!: ElementRef<HTMLInputElement>;
  
  user: User | null = null;
  isEditing = false;
  isUploading = false;
  uploadError = '';
  uploadSuccess = '';
  
  // Edit form fields
  editForm = {
    name: '',
    phone: '',
    parish: ''
  };
  
  // Jamaica parishes
  parishes = [
    'Kingston', 'St. Andrew', 'St. Thomas', 'Portland', 'St. Mary',
    'St. Ann', 'Trelawny', 'St. James', 'Hanover', 'Westmoreland',
    'St. Elizabeth', 'Manchester', 'Clarendon', 'St. Catherine'
  ];

  constructor(
    private authService: AuthService,
    private http: HttpClient
  ) {}

  ngOnInit(): void {
    this.loadUser();
  }

  loadUser(): void {
    this.user = this.authService.user;
    if (!this.user) {
      this.authService.verifyToken().subscribe({
        next: (response) => {
          this.user = response.user;
          this.initEditForm();
        },
        error: () => (this.user = null),
      });
    } else {
      this.initEditForm();
    }
  }

  initEditForm(): void {
    if (this.user) {
      this.editForm = {
        name: this.user.name || '',
        phone: (this.user as any).phone || '',
        parish: (this.user as any).parish || ''
      };
    }
  }

  getInitials(): string {
    if (!this.user?.name) return '?';
    const names = this.user.name.split(' ');
    if (names.length >= 2) {
      return names[0][0] + names[1][0];
    }
    return names[0][0];
  }

  getAvatarUrl(): string | null {
    return (this.user as any)?.avatar_url || null;
  }

  // Trigger file input - works on both iOS and Android
  triggerFileInput(): void {
    this.fileInput.nativeElement.click();
  }

  // Handle file selection from camera or gallery
  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (!input.files || input.files.length === 0) return;

    const file = input.files[0];
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
      this.uploadError = 'Please select an image file';
      return;
    }

    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      this.uploadError = 'Image must be less than 5MB';
      return;
    }

    this.uploadProfilePhoto(file);
  }

  uploadProfilePhoto(file: File): void {
    this.isUploading = true;
    this.uploadError = '';
    this.uploadSuccess = '';

    const formData = new FormData();
    formData.append('file', file);

    this.http.post<any>(`${environment.apiUrl}/user/avatar`, formData).subscribe({
      next: (response) => {
        this.isUploading = false;
        this.uploadSuccess = 'Profile photo updated!';
        
        // Update user object with new avatar
        if (this.user && response.avatar_url) {
          (this.user as any).avatar_url = response.avatar_url;
          this.authService.setUser({ avatar_url: response.avatar_url });
        }
        
        // Clear success message after 3 seconds
        setTimeout(() => this.uploadSuccess = '', 3000);
      },
      error: (err) => {
        this.isUploading = false;
        this.uploadError = err.error?.detail || 'Failed to upload photo. Please try again.';
      }
    });
  }

  toggleEdit(): void {
    this.isEditing = !this.isEditing;
    if (this.isEditing) {
      this.initEditForm();
    }
  }

  saveProfile(): void {
    this.http.put<any>(`${environment.apiUrl}/user/profile`, this.editForm).subscribe({
      next: (response) => {
        if (this.user) {
          this.user.name = this.editForm.name;
          (this.user as any).phone = this.editForm.phone;
          (this.user as any).parish = this.editForm.parish;
          this.authService.setUser(this.editForm);
        }
        this.isEditing = false;
        this.uploadSuccess = 'Profile updated successfully!';
        setTimeout(() => this.uploadSuccess = '', 3000);
      },
      error: (err) => {
        this.uploadError = err.error?.detail || 'Failed to update profile';
      }
    });
  }

  getDashboardLink(): string {
    if (!this.user) return '/login';
    if (this.user.role === 'admin') return '/admin-dashboard';
    if (this.user.role === 'volunteer') return '/volunteer-dashboard';
    return '/user-dashboard';
  }

  getVolunteerStat(stat: string): number {
    const userAny = this.user as any;
    if (!userAny?.volunteer_stats) {
      if (stat === 'level') return 1;
      return 0;
    }
    return userAny.volunteer_stats[stat] || (stat === 'level' ? 1 : 0);
  }

  isUserActive(): boolean {
    return (this.user as any)?.is_active !== false;
  }

  getUserPhone(): string | null {
    return (this.user as any)?.phone || null;
  }

  getUserParish(): string | null {
    const parish = (this.user as any)?.parish;
    if (!parish) return null;
    return parish.replace('_', ' ').replace(/\b\w/g, (l: string) => l.toUpperCase());
  }
}
