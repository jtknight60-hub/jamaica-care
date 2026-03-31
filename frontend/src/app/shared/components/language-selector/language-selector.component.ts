import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TranslationService, Language, LanguageInfo } from '../../../services/translation.service';

@Component({
  selector: 'app-language-selector',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="language-selector" data-testid="language-selector">
      <button 
        class="lang-toggle" 
        (click)="toggleDropdown($event)"
        [attr.aria-expanded]="isOpen">
        <span class="current-flag">{{ getCurrentFlag() }}</span>
        <span class="current-lang">{{ getCurrentLangName() }}</span>
        <i class="fas fa-chevron-down" [class.rotated]="isOpen"></i>
      </button>
      
      <div class="lang-dropdown" [class.open]="isOpen">
        <button 
          *ngFor="let lang of translationService.languages"
          class="lang-option"
          [class.active]="translationService.currentLang() === lang.code"
          (click)="selectLanguage(lang.code)"
          [attr.data-testid]="'lang-' + lang.code">
          <span class="flag">{{ lang.flag }}</span>
          <span class="name">{{ lang.nativeName }}</span>
          <i class="fas fa-check" *ngIf="translationService.currentLang() === lang.code"></i>
        </button>
      </div>
    </div>
  `,
  styles: [`
    .language-selector {
      position: relative;
    }

    .lang-toggle {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 14px;
      background: rgba(255, 255, 255, 0.15);
      border: 1px solid rgba(255, 255, 255, 0.3);
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s ease;
      color: white;
    }

    .lang-toggle:hover {
      background: rgba(255, 255, 255, 0.25);
      border-color: rgba(255, 255, 255, 0.5);
    }

    .current-flag {
      font-size: 18px;
    }

    .current-lang {
      font-size: 14px;
      font-weight: 500;
    }

    .lang-toggle i {
      font-size: 10px;
      transition: transform 0.2s;
    }

    .lang-toggle i.rotated {
      transform: rotate(180deg);
    }

    .lang-dropdown {
      position: absolute;
      top: calc(100% + 8px);
      right: 0;
      min-width: 200px;
      background: #ffffff;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
      opacity: 0;
      visibility: hidden;
      transform: translateY(-10px);
      transition: all 0.2s ease;
      z-index: 1050;
      overflow: hidden;
      max-height: 350px;
      overflow-y: auto;
    }

    .lang-dropdown.open {
      opacity: 1;
      visibility: visible;
      transform: translateY(0);
    }

    .lang-option {
      display: flex;
      align-items: center;
      gap: 12px;
      width: 100%;
      padding: 12px 16px;
      background: transparent;
      border: none;
      cursor: pointer;
      transition: background 0.2s;
      color: #1e293b;
      text-align: left;
    }

    .lang-option:hover {
      background: #f1f5f9;
    }

    .lang-option.active {
      background: rgba(16, 185, 129, 0.1);
    }

    .lang-option .flag {
      font-size: 20px;
    }

    .lang-option .name {
      flex: 1;
      font-size: 14px;
      font-weight: 500;
    }

    .lang-option i {
      color: #10b981;
      font-size: 12px;
    }

    /* Scrollbar styling */
    .lang-dropdown::-webkit-scrollbar {
      width: 6px;
    }

    .lang-dropdown::-webkit-scrollbar-track {
      background: transparent;
    }

    .lang-dropdown::-webkit-scrollbar-thumb {
      background: #cbd5e1;
      border-radius: 3px;
    }

    /* Dark mode support */
    :host-context([data-theme="dark"]) .lang-dropdown {
      background: #1e293b;
      border-color: #334155;
    }

    :host-context([data-theme="dark"]) .lang-option {
      color: #f1f5f9;
    }

    :host-context([data-theme="dark"]) .lang-option:hover {
      background: #334155;
    }

    :host-context([data-theme="dark"]) .lang-option.active {
      background: rgba(16, 185, 129, 0.2);
    }
  `]
})
export class LanguageSelectorComponent {
  translationService = inject(TranslationService);
  isOpen = false;

  toggleDropdown(event: Event) {
    event.stopPropagation();
    this.isOpen = !this.isOpen;
    
    if (this.isOpen) {
      // Close when clicking outside
      setTimeout(() => {
        document.addEventListener('click', this.closeDropdown);
      });
    }
  }

  closeDropdown = () => {
    this.isOpen = false;
    document.removeEventListener('click', this.closeDropdown);
  };

  selectLanguage(lang: Language) {
    this.translationService.setLanguage(lang);
    this.isOpen = false;
  }

  getCurrentFlag(): string {
    const lang = this.translationService.getCurrentLanguageInfo();
    return lang?.flag || '🌐';
  }

  getCurrentLangName(): string {
    const lang = this.translationService.getCurrentLanguageInfo();
    return lang?.nativeName || 'English';
  }

  ngOnDestroy() {
    document.removeEventListener('click', this.closeDropdown);
  }
}
