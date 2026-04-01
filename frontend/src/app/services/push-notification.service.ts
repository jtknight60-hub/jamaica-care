import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable } from 'rxjs';
import { environment } from '../environments/environment';

export interface PushSubscription {
  endpoint: string;
  keys: {
    p256dh: string;
    auth: string;
  };
}

export interface PushStatus {
  subscribed: boolean;
  subscription_count: number;
  notify_push_enabled: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class PushNotificationService {
  private swRegistration: ServiceWorkerRegistration | null = null;
  private isSubscribed = new BehaviorSubject<boolean>(false);
  private isSupported = new BehaviorSubject<boolean>(false);
  private permissionStatus = new BehaviorSubject<NotificationPermission>('default');
  
  // VAPID public key - fetched from backend on init
  private vapidPublicKey: string | null = null;

  constructor(private http: HttpClient) {
    this.checkSupport();
  }

  get subscriptionStatus(): Observable<boolean> {
    return this.isSubscribed.asObservable();
  }
  
  get supported(): Observable<boolean> {
    return this.isSupported.asObservable();
  }
  
  get permission(): Observable<NotificationPermission> {
    return this.permissionStatus.asObservable();
  }

  private checkSupport(): void {
    const supported = 'serviceWorker' in navigator && 
                      'PushManager' in window && 
                      'Notification' in window;
    this.isSupported.next(supported);
    
    if (supported) {
      this.permissionStatus.next(Notification.permission);
    }
  }

  async initialize(): Promise<void> {
    if (!this.isSupported.value) {
      console.warn('Push notifications not supported');
      return;
    }
    
    try {
      // Fetch VAPID key from backend
      await this.fetchVapidKey();
      
      // Register service worker
      this.swRegistration = await navigator.serviceWorker.register('/sw-custom.js');
      console.log('Service Worker registered for push notifications');
      
      // Check existing subscription
      await this.checkSubscription();
      
      // Update permission status
      this.permissionStatus.next(Notification.permission);
    } catch (error) {
      console.error('Push notification initialization failed:', error);
    }
  }
  
  private async fetchVapidKey(): Promise<void> {
    try {
      const response = await this.http.get<{ publicKey: string }>(
        `${environment.apiUrl}/push/vapid-public-key`
      ).toPromise();
      
      if (response?.publicKey) {
        this.vapidPublicKey = response.publicKey;
        console.log('VAPID public key loaded');
      }
    } catch (error) {
      console.error('Failed to fetch VAPID key:', error);
    }
  }

  private async checkSubscription(): Promise<void> {
    if (!this.swRegistration) return;
    
    const subscription = await this.swRegistration.pushManager.getSubscription();
    this.isSubscribed.next(!!subscription);
  }

  async requestPermission(): Promise<NotificationPermission> {
    if (!('Notification' in window)) {
      console.warn('This browser does not support notifications');
      return 'denied';
    }
    const permission = await Notification.requestPermission();
    this.permissionStatus.next(permission);
    return permission;
  }

  async subscribe(): Promise<boolean> {
    if (!this.isSupported.value) {
      console.error('Push notifications not supported');
      return false;
    }
    
    // Ensure initialization
    if (!this.swRegistration || !this.vapidPublicKey) {
      await this.initialize();
    }
    
    if (!this.swRegistration || !this.vapidPublicKey) {
      console.error('Service Worker or VAPID key not available');
      return false;
    }

    try {
      const permission = await this.requestPermission();
      if (permission !== 'granted') {
        console.warn('Notification permission denied');
        return false;
      }

      const subscription = await this.swRegistration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: this.urlBase64ToUint8Array(this.vapidPublicKey) as any
      });

      // Send subscription to backend
      await this.sendSubscriptionToBackend(subscription);
      
      this.isSubscribed.next(true);
      console.log('Successfully subscribed to push notifications');
      return true;
    } catch (error) {
      console.error('Failed to subscribe to push notifications:', error);
      return false;
    }
  }

  async unsubscribe(): Promise<boolean> {
    if (!this.swRegistration) return false;

    try {
      const subscription = await this.swRegistration.pushManager.getSubscription();
      if (subscription) {
        await subscription.unsubscribe();
        await this.removeSubscriptionFromBackend(subscription.endpoint);
      }
      this.isSubscribed.next(false);
      return true;
    } catch (error) {
      console.error('Failed to unsubscribe:', error);
      return false;
    }
  }
  
  /**
   * Get subscription status from backend
   */
  getStatus(): Observable<PushStatus> {
    return this.http.get<PushStatus>(`${environment.apiUrl}/push/status`);
  }
  
  /**
   * Send test notification
   */
  sendTestNotification(): Observable<{ success: boolean; message: string }> {
    return this.http.post<{ success: boolean; message: string }>(
      `${environment.apiUrl}/push/test`,
      {}
    );
  }

  private async sendSubscriptionToBackend(subscription: PushSubscriptionJSON): Promise<void> {
    await this.http.post(`${environment.apiUrl}/push/subscribe`, {
      subscription: subscription
    }).toPromise();
  }

  private async removeSubscriptionFromBackend(endpoint: string): Promise<void> {
    await this.http.post(`${environment.apiUrl}/push/unsubscribe`, {
      endpoint: endpoint
    }).toPromise();
  }

  private urlBase64ToUint8Array(base64String: string): ArrayBuffer {
    const padding = '='.repeat((4 - base64String.length % 4) % 4);
    const base64 = (base64String + padding)
      .replace(/-/g, '+')
      .replace(/_/g, '/');

    const rawData = window.atob(base64);
    const outputArray = new Uint8Array(rawData.length);

    for (let i = 0; i < rawData.length; ++i) {
      outputArray[i] = rawData.charCodeAt(i);
    }
    return outputArray.buffer;
  }

  // Show local notification (for testing or in-app alerts)
  showLocalNotification(title: string, options?: NotificationOptions): void {
    if (Notification.permission === 'granted') {
      new Notification(title, {
        icon: '/assets/icons/icon-192x192.png',
        badge: '/assets/icons/icon-72x72.png',
        ...options
      });
    }
  }
  
  /**
   * Check if push is fully enabled
   */
  get isEnabled(): boolean {
    return this.isSupported.value && 
           Notification.permission === 'granted' && 
           this.isSubscribed.value;
  }
}
