import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, timeout, retry, catchError, of, delay } from 'rxjs';

import { environment } from '../environments/environment';

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

@Injectable({
  providedIn: 'root',
})
export class ChatService {
  private apiUrl = `${environment.apiUrl}/chat`;

  constructor(private http: HttpClient) {}

  sendMessage(message: string, messages: ChatMessage[]): Observable<{ reply: string }> {
    return this.http
      .post<{ reply: string }>(this.apiUrl, { message, messages })
      .pipe(
        timeout(30000), // Increased timeout for cold starts
        retry({ count: 1, delay: 1000 }) // Retry once after 1 second if failed
      );
  }

  /**
   * Warm up the LLM connection to reduce first message latency
   * Sends a lightweight ping that doesn't consume much resources
   */
  warmUp(): Observable<{ status: string }> {
    return this.http
      .get<{ status: string }>(`${environment.apiUrl}/chat/warmup`)
      .pipe(
        timeout(10000),
        catchError(() => of({ status: 'skipped' }))
      );
  }
}
