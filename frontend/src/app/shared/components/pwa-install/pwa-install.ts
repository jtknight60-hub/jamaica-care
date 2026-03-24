import { Component, OnInit, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-pwa-install',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="pwa-install-banner" *ngIf="showInstallBanner" data-testid="pwa-install-banner">
      <div class="banner-content">
        <div class="app-info">
          <img src="assets/icons/icon-72x72.png" alt="Jamaica Care" class="app-icon">
          <div class="app-text">
            <strong>Install Jamaica Care</strong>
            <small>Add to your home screen for quick access</small>
          </div>
        </div>
        <div class="banner-actions">
          <button class="btn btn-link text-muted btn-sm" (click)="dismissBanner()">Not now</button>
          <button class="btn btn-success btn-sm" (click)="installApp()" data-testid="pwa-install-btn">
            <i class="fas fa-download me-1"></i>Install
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .pwa-install-banner {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
      border-top: 1px solid rgba(0,176,155,0.3);
      padding: 1rem;
      z-index: 9999;
      animation: slideUp 0.3s ease;
    }

    @keyframes slideUp {
      from { transform: translateY(100%); }
      to { transform: translateY(0); }
    }

    .banner-content {
      display: flex;
      align-items: center;
      justify-content: space-between;
      max-width: 600px;
      margin: 0 auto;
      gap: 1rem;
    }

    .app-info {
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }

    .app-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
    }

    .app-text {
      display: flex;
      flex-direction: column;
      color: white;
    }

    .app-text small {
      color: rgba(255,255,255,0.7);
      font-size: 0.8rem;
    }

    .banner-actions {
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    @media (max-width: 480px) {
      .banner-content {
        flex-direction: column;
        text-align: center;
      }
      
      .app-info {
        flex-direction: column;
      }
    }
  `]
})
export class PwaInstallComponent implements OnInit {
  deferredPrompt: any;
  showInstallBanner = false;

  ngOnInit() {
    // Check if already installed
    if (window.matchMedia('(display-mode: standalone)').matches) {
      return;
    }

    // Check if user dismissed before
    const dismissed = localStorage.getItem('pwa-install-dismissed');
    if (dismissed) {
      const dismissedDate = new Date(dismissed);
      const now = new Date();
      // Show again after 7 days
      if ((now.getTime() - dismissedDate.getTime()) < 7 * 24 * 60 * 60 * 1000) {
        return;
      }
    }
  }

  @HostListener('window:beforeinstallprompt', ['$event'])
  onBeforeInstallPrompt(e: Event) {
    e.preventDefault();
    this.deferredPrompt = e;
    this.showInstallBanner = true;
  }

  async installApp() {
    if (!this.deferredPrompt) return;

    this.deferredPrompt.prompt();
    const { outcome } = await this.deferredPrompt.userChoice;
    
    if (outcome === 'accepted') {
      console.log('User accepted the install prompt');
    }
    
    this.deferredPrompt = null;
    this.showInstallBanner = false;
  }

  dismissBanner() {
    this.showInstallBanner = false;
    localStorage.setItem('pwa-install-dismissed', new Date().toISOString());
  }
}
