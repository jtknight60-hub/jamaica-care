import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { environment } from '../../environments/environment';
import { AuthService } from '../../services/auth.service';
import { ImageCropperModalComponent } from '../../shared/components/image-cropper-modal/image-cropper-modal';
import { PushNotificationToggleComponent } from '../../shared/components/push-notification-toggle/push-notification-toggle';
import { UserReviewsComponent } from '../../shared/components/user-reviews/user-reviews';
import { TranslationService } from '../../services/translation.service';

interface UserProfile {
  id: string;
  name: string;
  email: string;
  role: string;
  phone?: string;
  parish?: string;
  avatar_url?: string;
  is_verified?: boolean;
  is_premium?: boolean;
  latitude?: number;
  longitude?: number;
}

interface Skill {
  id: string;
  name: string;
  icon: string;
  description: string;
}

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, ImageCropperModalComponent, PushNotificationToggleComponent, UserReviewsComponent],
  templateUrl: './profile.html',
  styleUrls: ['./profile.css']
})
export class ProfileComponent implements OnInit {
  private http = inject(HttpClient);
  private toastr = inject(ToastrService);
  private authService = inject(AuthService);
  private cdr = inject(ChangeDetectorRef);
  public translationService = inject(TranslationService);

  profile: UserProfile | null = null;
  loading = true;
  saving = false;
  uploadingAvatar = false;

  editMode = false;
  editForm = {
    name: '',
    phone: '',
    parish: ''
  };

  parishes = [
    { id: 'kingston', name: 'Kingston' },
    { id: 'st_andrew', name: 'St. Andrew' },
    { id: 'st_thomas', name: 'St. Thomas' },
    { id: 'portland', name: 'Portland' },
    { id: 'st_mary', name: 'St. Mary' },
    { id: 'st_ann', name: 'St. Ann' },
    { id: 'trelawny', name: 'Trelawny' },
    { id: 'st_james', name: 'St. James' },
    { id: 'hanover', name: 'Hanover' },
    { id: 'westmoreland', name: 'Westmoreland' },
    { id: 'st_elizabeth', name: 'St. Elizabeth' },
    { id: 'manchester', name: 'Manchester' },
    { id: 'clarendon', name: 'Clarendon' },
    { id: 'st_catherine', name: 'St. Catherine' }
  ];

  volunteerStats: any = null;

  // Skills state
  availableSkills: Skill[] = [];
  mySkills: string[] = [];
  skillsEditMode = false;
  savingSkills = false;

  // Image cropper state
  showCropper = false;
  selectedImageFile: File | null = null;
  cropperLoading = false;

  ngOnInit() {
    this.loadProfile();
    this.loadAvailableSkills();
  }

  loadProfile() {
    this.loading = true;
    console.log('Profile: Loading profile...');
    this.http.get<UserProfile>(`${environment.apiUrl}/users/profile`).subscribe({
      next: (data) => {
        console.log('Profile: Got data', data);
        this.profile = data;
        this.editForm = {
          name: data.name || '',
          phone: data.phone || '',
          parish: data.parish || ''
        };
        this.loading = false;
        console.log('Profile: Loading set to false');
        this.cdr.detectChanges();

        if (data.role === 'volunteer') {
          this.loadVolunteerStats(data.id);
        }
      },
      error: (err) => {
        console.error('Profile: Error loading', err);
        this.toastr.error('Failed to load profile');
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  loadVolunteerStats(userId: string) {
    this.http.get<any>(`${environment.apiUrl}/volunteers/${userId}/stats`).subscribe({
      next: (data) => {
        this.volunteerStats = data;
      },
      error: () => {}
    });
    
    // Also load volunteer's skills
    this.loadMySkills();
  }

  loadAvailableSkills() {
    this.http.get<any>(`${environment.apiUrl}/volunteer/skills/available`).subscribe({
      next: (data) => {
        this.availableSkills = data.skills || [];
      },
      error: () => {
        this.availableSkills = [];
      }
    });
  }

  loadMySkills() {
    this.http.get<any>(`${environment.apiUrl}/volunteer/skills/my`).subscribe({
      next: (data) => {
        this.mySkills = data.skills || [];
      },
      error: () => {
        this.mySkills = [];
      }
    });
  }

  toggleSkillsEditMode() {
    this.skillsEditMode = !this.skillsEditMode;
  }

  toggleSkill(skillId: string) {
    const index = this.mySkills.indexOf(skillId);
    if (index > -1) {
      this.mySkills.splice(index, 1);
    } else {
      this.mySkills.push(skillId);
    }
  }

  hasSkill(skillId: string): boolean {
    return this.mySkills.includes(skillId);
  }

  saveSkills() {
    this.savingSkills = true;
    this.http.put<any>(`${environment.apiUrl}/volunteer/skills/my`, { skills: this.mySkills }).subscribe({
      next: (data) => {
        this.mySkills = data.skills || [];
        this.skillsEditMode = false;
        this.savingSkills = false;
        this.toastr.success('Skills updated successfully!');
      },
      error: () => {
        this.savingSkills = false;
        this.toastr.error('Failed to update skills');
      }
    });
  }

  getSkillById(skillId: string): Skill | undefined {
    return this.availableSkills.find(s => s.id === skillId);
  }

  toggleEditMode() {
    this.editMode = !this.editMode;
    if (!this.editMode && this.profile) {
      this.editForm = {
        name: this.profile.name || '',
        phone: this.profile.phone || '',
        parish: this.profile.parish || ''
      };
    }
  }

  saveProfile() {
    this.saving = true;
    this.http.put<UserProfile>(`${environment.apiUrl}/users/profile`, this.editForm).subscribe({
      next: (data) => {
        this.profile = data;
        this.editMode = false;
        this.saving = false;
        this.toastr.success('Profile updated successfully!');
        this.authService.setUser(data);
      },
      error: () => {
        this.toastr.error('Failed to update profile');
        this.saving = false;
      }
    });
  }

  onAvatarSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files || input.files.length === 0) return;

    const file = input.files[0];
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'];
    if (!allowedTypes.includes(file.type)) {
      this.toastr.error('Invalid file type. Please use JPEG, PNG, WebP, or GIF.');
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      this.toastr.error('File too large. Maximum size is 5MB.');
      return;
    }

    // Open cropper modal instead of uploading directly
    this.selectedImageFile = file;
    this.showCropper = true;
    
    // Reset the input so the same file can be selected again
    input.value = '';
  }

  onCropperCancelled() {
    this.showCropper = false;
    this.selectedImageFile = null;
  }

  onImageCropped(blob: Blob) {
    // Convert blob to file and upload
    const file = new File([blob], 'avatar.png', { type: 'image/png' });
    this.cropperLoading = true;
    this.uploadAvatar(file);
  }

  uploadAvatar(file: File) {
    this.uploadingAvatar = true;
    const formData = new FormData();
    formData.append('file', file);

    this.http.post<any>(`${environment.apiUrl}/users/avatar`, formData).subscribe({
      next: (response) => {
        if (this.profile) {
          this.profile.avatar_url = response.avatar_url;
        }
        this.uploadingAvatar = false;
        this.showCropper = false;
        this.selectedImageFile = null;
        this.cropperLoading = false;
        this.toastr.success('Profile picture updated!');
        if (this.profile) {
          this.authService.setUser(this.profile);
        }
        this.cdr.detectChanges();
      },
      error: (err) => {
        this.uploadingAvatar = false;
        this.cropperLoading = false;
        this.toastr.error(err.error?.detail || 'Failed to upload picture');
      }
    });
  }

  removeAvatar() {
    if (!confirm('Are you sure you want to remove your profile picture?')) return;

    this.http.delete<any>(`${environment.apiUrl}/users/avatar`).subscribe({
      next: () => {
        if (this.profile) {
          this.profile.avatar_url = undefined;
        }
        this.toastr.success('Profile picture removed');
        if (this.profile) {
          this.authService.setUser(this.profile);
        }
      },
      error: () => {
        this.toastr.error('Failed to remove picture');
      }
    });
  }

  getInitials(): string {
    if (!this.profile?.name) return '?';
    return this.profile.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
  }

  getRoleBadgeClass(): string {
    switch (this.profile?.role) {
      case 'admin': return 'bg-danger';
      case 'volunteer': return 'bg-success';
      default: return 'bg-primary';
    }
  }

  getLevelColor(level: number): string {
    if (level >= 10) return '#fbbf24';
    if (level >= 7) return '#a855f7';
    if (level >= 5) return '#3b82f6';
    if (level >= 3) return '#10b981';
    return '#64748b';
  }
}
