import { CommonModule } from '@angular/common';
import { Component, ChangeDetectorRef } from '@angular/core';
import { OnInit } from '@angular/core';
import { RouterModule } from '@angular/router';

import { AdminService } from '../../../services/admin.service';

@Component({
  selector: 'app-admin-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './admin-dashboard.html',
  styleUrls: ['./admin-dashboard.css'],
})
export class AdminDashboardComponent implements OnInit {
  users: any[] = [];
  requests: any[] = [];
  offers: any[] = [];
  message: string = '';

  constructor(
    private adminService: AdminService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.loadUsers();
    this.loadRequests();
    this.loadOffers();
  }

  loadUsers(): void {
    this.adminService.getUsers().subscribe({
      next: (data: any[]) => {
        this.users = data.map((user) => ({
          ...user,
          isActive: user.is_active !== false,
        }));
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error loading users:', err),
    });
  }

  loadRequests(): void {
    this.adminService.getRequests().subscribe({
      next: (data: any[]) => {
        this.requests = data;
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error loading requests:', err),
    });
  }

  loadOffers(): void {
    this.adminService.getOffers().subscribe({
      next: (data: any[]) => {
        this.offers = data;
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error loading offers:', err),
    });
  }

  deleteUser(id: number): void {
    this.adminService.deleteUser(id).subscribe({
      next: () => {
        this.message = 'User deleted successfully!';
        this.loadUsers();
      },
      error: (err: any) => console.error('Error deleting user:', err),
    });
  }

  toggleUserStatus(user: any): void {
    this.adminService.updateUserStatus(user.id).subscribe({
      next: (response: any) => {
        user.isActive = response?.is_active ?? !user.isActive;
        this.message = user.isActive ? 'User activated successfully!' : 'User deactivated successfully!';
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error updating user status:', err),
    });
  }

  updateRequestStatus(request: any, status: string): void {
    this.adminService.updateRequestStatus(request.id, status).subscribe({
      next: (updated: any) => {
        request.status = updated.status;
        this.message = 'Request status updated.';
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error updating request status:', err),
    });
  }

  updateOfferStatus(offer: any, status: string): void {
    this.adminService.updateOfferStatus(offer.id, status).subscribe({
      next: (updated: any) => {
        offer.status = updated.status;
        this.message = 'Offer status updated.';
        this.cdr.detectChanges();
      },
      error: (err: any) => console.error('Error updating offer status:', err),
    });
  }

  get totalUsers(): number {
    return this.users.length;
  }

  get activeUsers(): number {
    return this.users.filter((user) => user.isActive !== false).length;
  }

  get inactiveUsers(): number {
    return this.users.filter((user) => user.isActive === false).length;
  }

  get totalRequests(): number {
    return this.requests.length;
  }

  get totalOffers(): number {
    return this.offers.length;
  }
}
