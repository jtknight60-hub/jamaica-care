import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  // AUTH
  login(credentials: any): Observable<any> {
    return this.http.post(`${this.baseUrl}/auth/login`, credentials);
  }

  register(data: any): Observable<any> {
    return this.http.post(`${this.baseUrl}/auth/register`, data);
  }

  // REQUESTS
  getHelpRequests(): Observable<any> {
    return this.http.get(`${this.baseUrl}/requests`);
  }

  // OFFERS
  getOffers(): Observable<any> {
    return this.http.get(`${this.baseUrl}/offers`);
  }
}
