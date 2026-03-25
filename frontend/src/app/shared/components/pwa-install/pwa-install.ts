import { Component, OnInit, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-pwa-install',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="pwa-install-wrapper" *ngIf="showInstallBanner" data-testid="pwa-install-banner">
      <div class="pwa-install-banner">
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
    </div>
  `,
  styles: [`
    .pwa-install-wrapper {
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 9999;
      width: 100%;
      max-width: 500px;
      padding: 0 1rem;
      box-sizing: border-box;
    }

    .pwa-install-banner {
      background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
      border: 1px solid rgba(59, 130, 246, 0.2);
      border-radius: 16px;
      padding: 1rem 1.25rem;
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
      animation: slideUp 0.3s ease;
    }

    @keyframes slideUp {
      from { 
        transform: translateY(20px);
        opacity: 0;
      }
      to { 
        transform: translateY(0);
        opacity: 1;
      }
    }

    .banner-content {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
    }

    .app-info {
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }

    .app-icon {
      width: 44px;
      height: 44px;
      border-radius: 10px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }

    .app-text {
      display: flex;
      flex-direction: column;
      color: #1e293b;
    }

    .app-text strong {
      font-size: 0.95rem;
    }

    .app-text small {
      color: #64748b;
      font-size: 0.75rem;
    }

    .banner-actions {
      display: flex;
      align-items: center;
      gap: 0.5rem;
      flex-shrink: 0;
    }

    .btn-success {
      background: linear-gradient(135deg, #10b981, #059669);
      border: none;
      border-radius: 8px;
      padding: 0.5rem 1rem;
      font-weight: 600;
    }

    .btn-link {
      font-size: 0.8rem;
    }

    @media (max-width: 480px) {
      .pwa-install-wrapper {
        bottom: 10px;
        max-width: calc(100% - 20px);
      }

      .banner-content {
        flex-direction: column;
        text-align: center;
        gap: 0.75rem;
      }
      
      .app-info {
        flex-direction: column;
      }

      .banner-actions {
        width: 100%;
        justify-content: center;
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
