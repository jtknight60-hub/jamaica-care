import { CommonModule, TitleCasePipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { NavigationEnd, Router, RouterModule } from '@angular/router';
import { filter } from 'rxjs/operators';

import { AuthService } from '../../services/auth.service';
import { ThemeService } from '../../services/theme.service';
import { TranslationService } from '../../services/translation.service';
import { NotificationBellComponent } from '../../shared/components/notification-bell/notification-bell';
import { LanguageSelectorComponent } from '../../shared/components/language-selector/language-selector.component';

@Component({
  selector: 'app-header',
  standalone: true,
  templateUrl: './header.html',
  styleUrls: ['./header.css'],
  imports: [CommonModule, RouterModule, TitleCasePipe, FormsModule, NotificationBellComponent, LanguageSelectorComponent],
})
export class HeaderComponent implements OnInit {
  user: any = null;
  searchTerm = '';
  searchResults: Array<{ label: string; path: string }> = [];
  
  themeService = inject(ThemeService);
  translationService = inject(TranslationService);

  constructor(
    private router: Router,
    private auth: AuthService,
  ) {}

  ngOnInit(): void {
    this.user = this.auth.user;
    this.auth.user$.subscribe((user) => {
      this.user = user;
    });

    // Refresh user state when navigation changes
    this.router.events
      .pipe(filter((event) => event instanceof NavigationEnd))
      .subscribe(() => {
        this.user = this.auth.user;
      });
  }

  isAdmin(): boolean {
    return this.user && this.user.role === 'admin';
  }

  isUser(): boolean {
    return this.user && this.user.role === 'user';
  }

  isVolunteer(): boolean {
    return this.user && this.user.role === 'volunteer';
  }

  logout(): void {
    this.auth.logout();
    this.user = null;
    this.router.navigate(['/login']);
  }

  onSearch(): void {
    const term = this.searchTerm.trim().toLowerCase();
    const routes: Array<{ label: string; match: string[]; path: string }> = [
      { label: 'Home', match: ['home'], path: '/home' },
      { label: 'Requests', match: ['request', 'requests', 'help'], path: '/requests' },
      { label: 'Offers', match: ['offer', 'offers'], path: '/offers' },
      { label: 'Volunteer Offers', match: ['volunteer offers', 'volunteer offer'], path: '/volunteer-offers' },
      { label: 'User Dashboard', match: ['user dashboard', 'dashboard user'], path: '/user-dashboard' },
      { label: 'Volunteer Dashboard', match: ['volunteer dashboard', 'dashboard volunteer'], path: '/volunteer-dashboard' },
      { label: 'Admin Dashboard', match: ['admin dashboard', 'dashboard admin'], path: '/admin-dashboard' },
      { label: 'Profile', match: ['profile', 'account'], path: '/profile' },
      { label: 'Community', match: ['community'], path: '/community' },
      { label: 'Contact', match: ['contact'], path: '/contact' },
      { label: 'Privacy', match: ['privacy'], path: '/privacy' },
      { label: 'Terms', match: ['terms', 'about'], path: '/terms' },
      { label: 'Find Help', match: ['find help', 'map', 'location'], path: '/map' },
      { label: 'Login', match: ['login', 'sign in'], path: '/login' },
      { label: 'Register', match: ['register', 'sign up'], path: '/register' },
    ];

    if (!term) {
      this.searchResults = [];
      return;
    }

    this.searchResults = routes.filter((route) =>
      route.match.some((m) => term.includes(m) || m.includes(term)),
    );
  }

  onSearchInput(): void {
    this.onSearch();
  }

  selectSearchResult(result: { label: string; path: string }): void {
    this.router.navigate([result.path]);
    this.searchTerm = '';
    this.searchResults = [];
  }

  clearSearchResults(): void {
    setTimeout(() => {
      this.searchResults = [];
    }, 150);
  }

  getFirstName(): string {
    if (!this.user || !this.user.name) return '';
    const nameParts = this.user.name.trim().split(' ');
    return nameParts[0] || this.user.name;
  }
  
  toggleTheme(): void {
    this.themeService.toggleTheme();
  }
  
  isDarkMode(): boolean {
    return this.themeService.isDarkMode();
  }
  
  toggleLanguage(): void {
    const newLang = this.translationService.currentLang() === 'en' ? 'jm' : 'en';
    this.translationService.setLanguage(newLang);
  }
  
  isJamaican(): boolean {
    return this.translationService.currentLang() === 'jm';
  }
}
