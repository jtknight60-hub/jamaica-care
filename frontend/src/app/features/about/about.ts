import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { TranslationService } from '../../services/translation.service';

@Component({
  selector: 'app-about',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './about.html',
  styleUrl: './about.css'
})
export class AboutComponent {
  public translationService = inject(TranslationService);
  teamMembers = [
    { name: 'Jamaica Care Team', role: 'Community Support', image: 'https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=200' }
  ];

  get stats() {
    return [
      { value: '500+', labelKey: 'people_helped' },
      { value: '200+', labelKey: 'active_volunteers' },
      { value: '14', labelKey: 'parishes_covered' },
      { value: '24/7', labelKey: 'support_hours' }
    ];
  }
}
