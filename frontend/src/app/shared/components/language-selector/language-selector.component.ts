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
      background: var(--bg-secondary);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s ease;
      color: var(--text-primary);
    }

    .lang-toggle:hover {
      border-color: var(--accent-primary);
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
      background: var(--bg-primary);
      border: 1px solid var(--border-color);
      border-radius: 12px;
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
      opacity: 0;
      visibility: hidden;
      transform: translateY(-10px);
      transition: all 0.2s ease;
      z-index: 1000;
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
      color: var(--text-primary);
      text-align: left;
    }

    .lang-option:hover {
      background: var(--bg-secondary);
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
      background: var(--border-color);
      border-radius: 3px;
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
