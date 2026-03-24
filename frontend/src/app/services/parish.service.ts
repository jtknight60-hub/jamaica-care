import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { shareReplay } from 'rxjs/operators';
import { environment } from '../environments/environment';

export interface Parish {
  id: string;
  name: string;
  region: string;
}

@Injectable({
  providedIn: 'root'
})
export class ParishService {
  private http = inject(HttpClient);
  private parishes$: Observable<{ parishes: Parish[] }> | null = null;

  getParishes(): Observable<{ parishes: Parish[] }> {
    if (!this.parishes$) {
      this.parishes$ = this.http.get<{ parishes: Parish[] }>(`${environment.apiUrl}/parishes`)
        .pipe(shareReplay(1));
    }
    return this.parishes$;
  }

  getParish(id: string): Observable<Parish> {
    return this.http.get<Parish>(`${environment.apiUrl}/parishes/${id}`);
  }

  getRequestsByParish(parishId: string): Observable<any[]> {
    return this.http.get<any[]>(`${environment.apiUrl}/requests/parish/${parishId}`);
  }
}
