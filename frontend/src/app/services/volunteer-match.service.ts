import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface VolunteerStats {
  total_points: number;
  level: number;
  requests_completed: number;
  badges: any[];
}

export interface MatchedVolunteer {
  id: string;
  name: string;
  avatar_url?: string;
  parish?: string;
  is_verified: boolean;
  match_score: number;
  stats?: VolunteerStats;
  distance_km?: number;
}

export interface VolunteerMatchResponse {
  volunteers: MatchedVolunteer[];
  parish_filter?: string;
  radius_km?: number;
}

@Injectable({
  providedIn: 'root'
})
export class VolunteerMatchService {
  private http = inject(HttpClient);
  private apiUrl = environment.apiUrl;

  /**
   * Get matched volunteers for a help request based on parish
   */
  getMatchedVolunteers(parish?: string, requestId?: string, limit: number = 10): Observable<VolunteerMatchResponse> {
    const params: any = { limit: limit.toString() };
    if (parish) params.parish = parish;
    if (requestId) params.request_id = requestId;

    return this.http.get<VolunteerMatchResponse>(`${this.apiUrl}/volunteers/match`, { params });
  }

  /**
   * Get nearby volunteers based on coordinates
   */
  getNearbyVolunteers(latitude: number, longitude: number, radiusKm: number = 50, limit: number = 20): Observable<VolunteerMatchResponse> {
    return this.http.get<VolunteerMatchResponse>(`${this.apiUrl}/volunteers/nearby`, {
      params: {
        latitude: latitude.toString(),
        longitude: longitude.toString(),
        radius_km: radiusKm.toString(),
        limit: limit.toString()
      }
    });
  }
}
