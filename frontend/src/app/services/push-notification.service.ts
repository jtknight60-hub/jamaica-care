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

@Injectable({
  providedIn: 'root'
})
export class PushNotificationService {
  private swRegistration: ServiceWorkerRegistration | null = null;
  private isSubscribed = new BehaviorSubject<boolean>(false);
  
  // VAPID public key - this should match the backend
  private readonly vapidPublicKey = 'BEl62iUYgUivxIkv69yViEuiBIa-Ib9-SkvMeAtA3LFgDzkrxZJjSgSnfckjBJuBkr3qBUYIHBQFLXYp5Nksh8U';

  constructor(private http: HttpClient) {
    this.initServiceWorker();
  }

  get subscriptionStatus(): Observable<boolean> {
    return this.isSubscribed.asObservable();
  }

  private async initServiceWorker(): Promise<void> {
    if ('serviceWorker' in navigator && 'PushManager' in window) {
      try {
        this.swRegistration = await navigator.serviceWorker.ready;
        await this.checkSubscription();
      } catch (error) {
        console.error('Service Worker registration failed:', error);
      }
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
    return await Notification.requestPermission();
  }

  async subscribe(): Promise<boolean> {
    if (!this.swRegistration) {
      console.error('Service Worker not registered');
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

  private async sendSubscriptionToBackend(subscription: PushSubscriptionJSON): Promise<void> {
    const token = localStorage.getItem('token');
    if (!token) return;

    await this.http.post(`${environment.apiUrl}/push/subscribe`, {
      subscription: subscription
    }, {
      headers: { Authorization: `Bearer ${token}` }
    }).toPromise();
  }

  private async removeSubscriptionFromBackend(endpoint: string): Promise<void> {
    const token = localStorage.getItem('token');
    if (!token) return;

    await this.http.post(`${environment.apiUrl}/push/unsubscribe`, {
      endpoint: endpoint
    }, {
      headers: { Authorization: `Bearer ${token}` }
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
}
