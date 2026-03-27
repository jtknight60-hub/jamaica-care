import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class AdminService {
  private apiUrl = `${environment.apiUrl}/admin`;

  constructor(private http: HttpClient) {}

  getUsers(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/users`);
  }

  getRequests(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/requests`);
  }

  getOffers(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/offers`);
  }

  deleteUser(id: number | string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/users/${id}`);
  }

  updateUserStatus(id: number | string): Observable<any> {
    return this.http.put(`${this.apiUrl}/users/${id}/toggle`, {});
  }

  updateRequestStatus(id: number | string, status: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/requests/${id}?status=${status}`, {});
  }

  updateOfferStatus(id: number | string, status: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/offers/${id}?status=${status}`, {});
  }
  
  getAnalytics(): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/analytics`);
  }
}
