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
  private socket: Socket;

  constructor() {
    this.socket = io(environment.socketUrl, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: 5,
    });

    this.socket.on('connect', () => {
      console.log('Socket connected:', this.socket.id);
    });

    this.socket.on('disconnect', () => {
      console.log('Socket disconnected');
    });

    this.socket.on('connect_error', (error) => {
      console.error('Socket connection error:', error);
    });
  }

  joinRoom(roomId: string): void {
    if (roomId) {
      let name: string | undefined;
      try {
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        name = user?.name;
      } catch {
        name = undefined;
      }
      this.socket.emit('joinRoom', { roomId, name });
    }
  }

  sendLocation(roomId: string, location: LiveLocation): void {
    if (this.socket.connected) {
      this.socket.emit('locationUpdate', { roomId, ...location });
    }
  }

  onLiveLocation(): Observable<LiveLocation> {
    return new Observable((observer) => {
      this.socket.on('liveLocation', (loc: LiveLocation) => {
        observer.next(loc);
      });

      return () => {
        this.socket.off('liveLocation');
      };
    });
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
    }
  }
}
