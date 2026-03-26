import { Injectable, signal, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from '../environments/environment';

export type Language = 'en' | 'jm';

interface Translations {
  [key: string]: string;
}

@Injectable({
  providedIn: 'root'
})
export class TranslationService {
  private http = inject(HttpClient);
  private readonly LANG_KEY = 'jamaica-care-lang';
  
  currentLang = signal<Language>(this.getStoredLang());
  translations = signal<Translations>({});
  isLoading = signal(false);
  
  private defaultTranslations: { [lang: string]: Translations } = {
    en: {
      welcome: 'Welcome to Jamaica Care',
      help_needed: 'Help Needed',
      volunteer: 'Volunteer',
      user: 'User',
      create_request: 'Create Request',
      my_requests: 'My Requests',
      my_offers: 'My Offers',
      profile: 'Profile',
      settings: 'Settings',
      logout: 'Logout',
      login: 'Login',
      register: 'Register',
      email: 'Email',
      password: 'Password',
      name: 'Name',
      submit: 'Submit',
      cancel: 'Cancel',
      save: 'Save',
      delete: 'Delete',
      edit: 'Edit',
      view: 'View',
      search: 'Search',
      filter: 'Filter',
      status_pending: 'Pending',
      status_accepted: 'Accepted',
      status_completed: 'Completed',
      status_cancelled: 'Cancelled',
      home: 'Home',
      about: 'About',
      contact: 'Contact',
      donate: 'Donate',
      messages: 'Messages',
      calendar: 'Calendar',
      export: 'Export',
      dark_mode: 'Dark Mode',
      light_mode: 'Light Mode',
      language: 'Language'
    },
    jm: {
      welcome: 'Weh Gwaan! Welcome to Jamaica Care',
      help_needed: 'Help Need',
      volunteer: 'Voluntia',
      user: 'Yooza',
      create_request: 'Mek Request',
      my_requests: 'Mi Requests',
      my_offers: 'Mi Offers',
      profile: 'Profile',
      settings: 'Settings',
      logout: 'Log Out',
      login: 'Log Een',
      register: 'Sign Up',
      email: 'Email',
      password: 'Password',
      name: 'Name',
      submit: 'Sen Eet',
      cancel: 'Cancel',
      save: 'Save',
      delete: 'Dash Weh',
      edit: 'Change Eet',
      view: 'Look Pon',
      search: 'Search',
      filter: 'Filter',
      status_pending: 'A Wait',
      status_accepted: 'Tek Up',
      status_completed: 'Done Done',
      status_cancelled: 'Cancel Out',
      home: 'Home',
      about: 'Bout Wi',
      contact: 'Link Wi',
      donate: 'Gi Support',
      messages: 'Messages',
      calendar: 'Calendar',
      export: 'Export',
      dark_mode: 'Dark Mode',
      light_mode: 'Light Mode',
      language: 'Language'
    }
  };
  
  constructor() {
    this.loadTranslations(this.currentLang());
  }
  
  private getStoredLang(): Language {
    if (typeof localStorage !== 'undefined') {
      const stored = localStorage.getItem(this.LANG_KEY) as Language;
      if (stored === 'en' || stored === 'jm') {
        return stored;
      }
    }
    return 'en';
  }
  
  setLanguage(lang: Language): void {
    this.currentLang.set(lang);
    if (typeof localStorage !== 'undefined') {
      localStorage.setItem(this.LANG_KEY, lang);
    }
    this.loadTranslations(lang);
    
    // Also update server preference if logged in
    this.http.put(`${environment.apiUrl}/user/language`, null, {
      params: { language: lang }
    }).subscribe({
      error: () => {} // Silently fail if not logged in
    });
  }
  
  private loadTranslations(lang: Language): void {
    this.isLoading.set(true);
    
    // Try to load from server first
    this.http.get<{ language: string; translations: Translations }>(`${environment.apiUrl}/translations/${lang}`)
      .subscribe({
        next: (res) => {
          this.translations.set(res.translations);
          this.isLoading.set(false);
        },
        error: () => {
          // Fall back to local translations
          this.translations.set(this.defaultTranslations[lang] || this.defaultTranslations['en']);
          this.isLoading.set(false);
        }
      });
  }
  
  t(key: string): string {
    return this.translations()[key] || key;
  }
  
  get isJamaican(): boolean {
    return this.currentLang() === 'jm';
  }
}
