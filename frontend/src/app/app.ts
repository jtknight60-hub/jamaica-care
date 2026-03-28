import { Component, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ToastrService } from 'ngx-toastr';

import { FooterComponent } from './core/footer/footer';
import { HeaderComponent } from './core/header/header';
import { AiChatComponent } from './shared/components/ai-chat/ai-chat';
import { PwaInstallComponent } from './shared/components/pwa-install/pwa-install';
import { CookieConsentComponent } from './shared/components/cookie-consent/cookie-consent';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, HeaderComponent, FooterComponent, AiChatComponent, PwaInstallComponent, CookieConsentComponent],
  templateUrl: './app.html',
  styleUrls: ['./app.css'],
})
export class App {
  protected readonly title = signal('jamaica-care');

  constructor(private toastr: ToastrService) {}

  showSuccess(msg: string) {
    this.toastr.success(msg);
  }
}
