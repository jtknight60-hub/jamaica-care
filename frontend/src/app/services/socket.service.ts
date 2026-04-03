import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { io, Socket } from 'socket.io-client';

import { environment } from '../environments/environment';

export interface LiveLocation {
  lat: number;
  lng: number;
}

@Injectable({
  providedIn: 'root',
})
export class SocketService {
  private socket: Socket | null = null;

  constructor() {
    // Socket connection is now lazy - only connects when needed
  }

  private ensureConnected(): Socket {
    if (!this.socket) {
      this.socket = io(environment.socketUrl, {
        transports: ['websocket', 'polling'],
        reconnection: true,
        reconnectionDelay: 1000,
        reconnectionAttempts: 5,
        autoConnect: false // Don't auto-connect
      });

      this.socket.on('connect', () => {
        console.log('Socket connected:', this.socket?.id);
      });

      this.socket.on('disconnect', () => {
        console.log('Socket disconnected');
      });

      this.socket.on('connect_error', (error) => {
        console.error('Socket connection error:', error);
      });
      
      this.socket.connect();
    }
    return this.socket;
  }

  joinRoom(roomId: string): void {
    if (roomId) {
      const socket = this.ensureConnected();
      let name: string | undefined;
      try {
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        name = user?.name;
      } catch {
        name = undefined;
      }
      socket.emit('joinRoom', { roomId, name });
    }
  }

  sendLocation(roomId: string, location: LiveLocation): void {
    if (this.socket?.connected) {
      this.socket.emit('locationUpdate', { roomId, ...location });
    }
  }

  onLiveLocation(): Observable<LiveLocation> {
    const socket = this.ensureConnected();
    return new Observable((observer) => {
      socket.on('liveLocation', (loc: LiveLocation) => {
        observer.next(loc);
      });

      return () => {
        socket.off('liveLocation');
      };
    });
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
    }
  }
}
