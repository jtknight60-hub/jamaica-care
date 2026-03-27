import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface Company {
  id: string;
  name: string;
  email: string;
  phone?: string;
  website?: string;
  logo_url?: string;
  description?: string;
  industry?: string;
  size?: string;
  address?: string;
  parish?: string;
  status: string;
  total_volunteer_hours: number;
  total_requests_helped: number;
  total_members: number;
  created_at?: string;
}

export interface CompanyMember {
  id: string;
  user_id: string;
  name: string;
  email?: string;
  avatar_url?: string;
  role: string;
  volunteer_hours: number;
  requests_helped: number;
  is_active: boolean;
  joined_at?: string;
}

export interface TeamEvent {
  id: string;
  title: string;
  description?: string;
  event_date: string;
  duration_hours: number;
  location?: string;
  parish?: string;
  max_participants: number;
  participant_count?: number;
  category?: string;
  status: string;
}

export interface CorporatePlan {
  id: string;
  name: string;
  description?: string;
  price_monthly: number;
  price_yearly?: number;
  currency: string;
  max_members: number;
  max_events_per_month: number;
  features: string[];
  has_csr_reports: boolean;
  has_custom_branding: boolean;
  has_api_access: boolean;
  has_dedicated_support: boolean;
}

export interface Invite {
  id: string;
  code: string;
  email?: string;
  max_uses: number;
  uses: number;
  expires_at?: string;
  is_expired?: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class CorporateService {
  private http = inject(HttpClient);
  private apiUrl = environment.apiUrl;

  registerCompany(data: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/corporate/register`, data);
  }

  getMyCompany(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/my-company`);
  }

  updateCompany(data: any): Observable<any> {
    return this.http.put(`${this.apiUrl}/corporate/company`, data);
  }

  createInvite(data: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/corporate/invites`, data);
  }

  getInvites(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/invites`);
  }

  deleteInvite(inviteId: string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/corporate/invites/${inviteId}`);
  }

  joinCompany(code: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/corporate/join/${code}`, {});
  }

  getMembers(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/members`);
  }

  updateMemberRole(memberId: string, role: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/corporate/members/${memberId}/role?role=${role}`, {});
  }

  removeMember(memberId: string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/corporate/members/${memberId}`);
  }

  createEvent(data: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/corporate/events`, data);
  }

  getEvents(status?: string): Observable<any> {
    const url = status 
      ? `${this.apiUrl}/corporate/events?status=${status}`
      : `${this.apiUrl}/corporate/events`;
    return this.http.get(url);
  }

  getEvent(eventId: string): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/events/${eventId}`);
  }

  registerForEvent(eventId: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/corporate/events/${eventId}/register`, {});
  }

  unregisterFromEvent(eventId: string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/corporate/events/${eventId}/register`);
  }

  getDashboard(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/dashboard`);
  }

  getCSRReport(format: string = 'json'): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/reports/csr?format=${format}`);
  }

  getLeaderboard(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/leaderboard`);
  }

  getPlans(): Observable<any> {
    return this.http.get(`${this.apiUrl}/corporate/plans`);
  }
}
