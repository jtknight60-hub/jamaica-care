import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, BehaviorSubject } from 'rxjs';
import { environment } from '../environments/environment';

export interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  status: string;
  read?: boolean;
  created_at: string;
  link?: string;
  data?: any;
  request_id?: string;
  request_details?: {
    title: string;
    description?: string;
    parish?: string;
    category?: string;
    urgency?: string;
  };
  action_taken?: string;
}

export interface NotificationsResponse {
  notifications: Notification[];
  unread_count: number;
}

@Injectable({
  providedIn: 'root'
})
export class NotificationService {
  private http = inject(HttpClient);
  private notificationsSubject = new BehaviorSubject<Notification[]>([]);
  private unreadCountSubject = new BehaviorSubject<number>(0);
  private wsConnection: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;

  notifications$ = this.notificationsSubject.asObservable();
  pushPermission: NotificationPermission = 'default';

  constructor() {
    this.checkPushPermission();
  }

  getUnreadCount() {
    return this.unreadCountSubject.asObservable();
  }

  getNotifications(): Observable<NotificationsResponse> {
    return this.http.get<NotificationsResponse>(`${environment.apiUrl}/notifications`);
  }

  loadNotifications(): void {
    this.getNotifications().subscribe({
      next: (response) => {
        this.notificationsSubject.next(response.notifications || []);
        this.unreadCountSubject.next(response.unread_count || 0);
      },
      error: () => {
        this.unreadCountSubject.next(0);
      }
    });
  }

  markAsRead(notificationId: string): Observable<any> {
    return this.http.put(`${environment.apiUrl}/notifications/${notificationId}/read`, {});
  }

  markAllAsRead(): Observable<any> {
    return this.http.put(`${environment.apiUrl}/notifications/read-all`, {});
  }

  // ============== WebSocket Methods ==============

  connectWebSocket(userId: string) {
    if (this.wsConnection && this.wsConnection.readyState === WebSocket.OPEN) {
      return;
    }

    // Determine WebSocket URL - use internal connection
    const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsHost = window.location.host;
    const wsUrl = `${wsProtocol}//${wsHost}/api/ws/notifications/${userId}`;

    try {
      this.wsConnection = new WebSocket(wsUrl);

      this.wsConnection.onopen = () => {
        console.log('WebSocket connected for notifications');
        this.reconnectAttempts = 0;
      };

      this.wsConnection.onmessage = (event) => {
        try {
          const notification = JSON.parse(event.data);
          this.handleIncomingNotification(notification);
        } catch (e) {
          console.error('Failed to parse WebSocket message:', e);
        }
      };

      this.wsConnection.onclose = () => {
        console.log('WebSocket disconnected');
        this.attemptReconnect(userId);
      };

      this.wsConnection.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    } catch (e) {
      console.error('Failed to create WebSocket:', e);
    }
  }

  private attemptReconnect(userId: string) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
      setTimeout(() => this.connectWebSocket(userId), delay);
    }
  }

  disconnectWebSocket() {
    if (this.wsConnection) {
      this.wsConnection.close();
      this.wsConnection = null;
    }
  }

  private handleIncomingNotification(notification: Notification) {
    // Add to notifications list
    const current = this.notificationsSubject.value;
    this.notificationsSubject.next([notification, ...current]);
    this.unreadCountSubject.next(this.unreadCountSubject.value + 1);

    // Show browser notification if permitted
    this.showPushNotification(notification);
  }

  // ============== Push Notification Methods ==============

  async checkPushPermission() {
    if ('Notification' in window) {
      this.pushPermission = Notification.permission;
    }
  }

  async requestPushPermission(): Promise<boolean> {
    if (!('Notification' in window)) {
      console.log('Browser does not support notifications');
      return false;
    }

    if (Notification.permission === 'granted') {
      return true;
    }

    if (Notification.permission !== 'denied') {
      const permission = await Notification.requestPermission();
      this.pushPermission = permission;
      return permission === 'granted';
    }

    return false;
  }

  showPushNotification(notification: Notification) {
    if (this.pushPermission !== 'granted') return;
    if (typeof Notification === 'undefined') return;

    try {
      const options: NotificationOptions = {
        body: notification.message,
        icon: '/assets/icons/icon-192x192.png',
        badge: '/assets/icons/icon-72x72.png',
        tag: notification.id,
        data: notification.data
      };

      const browserNotification = new Notification(notification.title, options);

      browserNotification.onclick = () => {
        window.focus();
        if (notification.link) {
          window.location.href = notification.link;
        }
        browserNotification.close();
      };

      // Auto-close after 10 seconds
      setTimeout(() => browserNotification.close(), 10000);
    } catch (e) {
      console.error('Failed to show notification:', e);
    }
  }

  // ============== Utility Methods ==============

  addLocalNotification(notification: Notification) {
    const current = this.notificationsSubject.value;
    this.notificationsSubject.next([notification, ...current]);
    this.unreadCountSubject.next(this.unreadCountSubject.value + 1);
    this.showPushNotification(notification);
  }

  clearNotifications() {
    this.notificationsSubject.next([]);
    this.unreadCountSubject.next(0);
  }
}
