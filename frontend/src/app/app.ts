import { Component, OnInit, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { CommonModule } from '@angular/common';
import { ToastrService } from 'ngx-toastr';

import { FooterComponent } from './core/footer/footer';
import { HeaderComponent } from './core/header/header';
import { AiChatComponent } from './shared/components/ai-chat/ai-chat';
import { PwaInstallComponent } from './shared/components/pwa-install/pwa-install';
import { CookieConsentComponent } from './shared/components/cookie-consent/cookie-consent';
import { SosButtonComponent } from './shared/components/sos-button/sos-button.component';
import { AiCoachComponent } from './shared/components/ai-coach/ai-coach.component';
import { AuthService } from './services/auth.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    RouterOutlet, 
    HeaderComponent, 
    FooterComponent, 
    AiChatComponent, 
    PwaInstallComponent, 
    CookieConsentComponent, 
    SosButtonComponent,
    AiCoachComponent
  ],
  templateUrl: './app.html',
  styleUrls: ['./app.css'],
})
export class App implements OnInit {
  protected readonly title = signal('jamaica-care');

  constructor(
    private toastr: ToastrService,
    public authService: AuthService
  ) {}
  
  ngOnInit(): void {
    // Auto-refresh token if expiring soon
    this.authService.autoRefreshIfNeeded();
  }

  showSuccess(msg: string) {
    this.toastr.success(msg);
  }
  
  get showVolunteerCoach(): boolean {
    const user = this.authService.user;
    return !!user && user.role === 'volunteer';
  }
}
