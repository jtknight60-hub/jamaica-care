import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class HelpRequestService {
  private apiUrl = `${environment.apiUrl}/requests`;

  constructor(private http: HttpClient) {}

  // ✅ Get all help requests
  getHelpRequests(): Observable<any> {
    return this.http.get(this.apiUrl);
  }

  // ✅ Create a new help request (the function your component expects)
  createRequest(data: any): Observable<any> {
    return this.http.post(this.apiUrl, data);
  }

  // (Optional) Get requests by user
  getRequestsByUser(userId: string): Observable<any> {
    return this.http.get(`${this.apiUrl}/user/${userId}`);
  }

  deleteRequest(requestId: string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/${requestId}`);
  }
}

// import { Injectable } from '@angular/core';
// import { HttpClient } from '@angular/common/http';
// import { Observable } from 'rxjs';

// @Injectable({
//   providedIn: 'root'
// })
// export class HelpRequestService {
//   private apiUrl = 'http://localhost:5000/help-requests'; // CHANGE if different

//   constructor(private http: HttpClient) {}

//   getHelpRequests(): Observable<any[]> {
//     return this.http.get<any[]>(this.apiUrl);
//   }

//   createRequest(request: any): Observable<any> {
//     return this.http.post(this.apiUrl, request, {
//       headers: { 'Content-Type': 'application/json' }
//     });
//   }
// }
