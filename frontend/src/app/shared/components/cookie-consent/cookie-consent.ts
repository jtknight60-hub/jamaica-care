import { CommonModule } from '@angular/common';
import { Component, OnInit, ChangeDetectorRef, NgZone } from '@angular/core';

@Component({
  selector: 'app-cookie-consent',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './cookie-consent.html',
  styleUrls: ['./cookie-consent.css']
})
export class CookieConsentComponent implements OnInit {
  showBanner = false;
  showPreferences = false;
  
  preferences = {
    necessary: true,
    analytics: false,
    marketing: false
  };

  constructor(
    private cdr: ChangeDetectorRef,
    private ngZone: NgZone
  ) {}

  ngOnInit(): void {
    const consent = localStorage.getItem('cookieConsent');
    if (!consent) {
      // Use NgZone to ensure Angular picks up the change
      this.ngZone.runOutsideAngular(() => {
        setTimeout(() => {
          this.ngZone.run(() => {
            this.showBanner = true;
            this.cdr.detectChanges();
          });
        }, 1000);
      });
    }
  }

  acceptAll(): void {
    this.preferences = {
      necessary: true,
      analytics: true,
      marketing: true
    };
    this.saveConsent();
  }

  declineOptional(): void {
    this.preferences = {
      necessary: true,
      analytics: false,
      marketing: false
    };
    this.saveConsent();
  }

  toggleAnalytics(): void {
    this.preferences.analytics = !this.preferences.analytics;
  }

  toggleMarketing(): void {
    this.preferences.marketing = !this.preferences.marketing;
  }

  savePreferences(): void {
    this.saveConsent();
  }

  private saveConsent(): void {
    localStorage.setItem('cookieConsent', JSON.stringify({
      timestamp: new Date().toISOString(),
      preferences: this.preferences
    }));
    this.showBanner = false;
    this.showPreferences = false;
  }

  openPreferences(): void {
    // Keep banner visible, show preferences modal
    this.showPreferences = true;
  }

  closePreferences(): void {
    // Just close the modal, keep banner visible
    this.showPreferences = false;
  }
}
