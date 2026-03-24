import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class OfferService {
  private apiUrl = `${environment.apiUrl}/offers`;

  constructor(private http: HttpClient) {}

  getOffers(): Observable<any> {
    return this.http.get(this.apiUrl);
  }

  createOffer(data: any): Observable<any> {
    return this.http.post(this.apiUrl, data);
  }

  updateOffer(offerId: string, status: string): Observable<any> {
    return this.http.put(`${this.apiUrl}/${offerId}`, { status });
  }
}
