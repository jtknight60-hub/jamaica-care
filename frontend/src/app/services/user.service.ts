import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class UserService {
  private apiUrl = `${environment.apiUrl}/users`;

  constructor(private http: HttpClient) {}

  getUsers(): Observable<any[]> {
    return this.http.get<any[]>(this.apiUrl);
  }

  updateUserStatus(userId: string, isActive: boolean): Observable<any> {
    return this.http.put(`${this.apiUrl}/${userId}/status`, { active: isActive });
  }

  updateLocation(latitude: number, longitude: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/location`, { latitude, longitude });
  }

  getNearbyVolunteers(maxDistanceKm: number = 10): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/volunteers?maxDistance=${maxDistanceKm}`);
  }
}
