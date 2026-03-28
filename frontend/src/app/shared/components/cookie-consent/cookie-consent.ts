import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';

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

  ngOnInit(): void {
    const consent = localStorage.getItem('cookieConsent');
    if (!consent) {
      setTimeout(() => {
        this.showBanner = true;
      }, 1000);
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
    this.showPreferences = false;
  }

  private saveConsent(): void {
    localStorage.setItem('cookieConsent', JSON.stringify({
      timestamp: new Date().toISOString(),
      preferences: this.preferences
    }));
    this.showBanner = false;
  }

  openPreferences(): void {
    this.showPreferences = true;
  }

  closePreferences(): void {
    this.showPreferences = false;
  }
}
