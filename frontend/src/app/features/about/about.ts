import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';

@Component({
  selector: 'app-about',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './about.html',
  styleUrl: './about.css'
})
export class AboutComponent {
  teamMembers = [
    { name: 'Jamaica Care Team', role: 'Community Support', image: 'https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=200' }
  ];

  stats = [
    { value: '500+', label: 'People Helped' },
    { value: '200+', label: 'Verified Volunteers' },
    { value: '14', label: 'Parishes Covered' },
    { value: '24/7', label: 'AI Support' }
  ];
}
