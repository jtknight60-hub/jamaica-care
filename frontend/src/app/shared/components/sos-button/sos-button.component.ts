import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';

@Component({
  selector: 'app-sos-button',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <button 
      class="floating-sos-button"
      (click)="goToSOS()"
      title="Emergency SOS"
      data-testid="floating-sos-button">
      <i class="fas fa-exclamation-triangle"></i>
      <span class="sos-text">SOS</span>
    </button>
  `,
  styles: [`
    .floating-sos-button {
      position: fixed;
      bottom: 100px;
      right: 24px;
      width: 60px;
      height: 60px;
      border-radius: 50%;
      background: linear-gradient(145deg, #ef4444, #dc2626);
      border: none;
      color: white;
      cursor: pointer;
      box-shadow: 0 4px 20px rgba(239, 68, 68, 0.4);
      transition: all 0.3s ease;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      z-index: 9998;
      animation: pulse-shadow 2s infinite;
    }

    .floating-sos-button:hover {
      transform: scale(1.1);
      box-shadow: 0 6px 30px rgba(239, 68, 68, 0.6);
    }

    .floating-sos-button i {
      font-size: 20px;
    }

    .sos-text {
      font-size: 10px;
      font-weight: bold;
      margin-top: 2px;
    }

    @keyframes pulse-shadow {
      0%, 100% {
        box-shadow: 0 4px 20px rgba(239, 68, 68, 0.4);
      }
      50% {
        box-shadow: 0 4px 30px rgba(239, 68, 68, 0.6);
      }
    }

    @media (max-width: 768px) {
      .floating-sos-button {
        bottom: 80px;
        right: 16px;
        width: 56px;
        height: 56px;
      }
    }
  `]
})
export class SosButtonComponent {
  constructor(private router: Router) {}

  goToSOS() {
    const token = localStorage.getItem('token');
    if (token) {
      this.router.navigate(['/sos']);
    } else {
      this.router.navigate(['/login']);
    }
  }
}
