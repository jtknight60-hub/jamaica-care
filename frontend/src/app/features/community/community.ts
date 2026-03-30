import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { AuthService } from '../../services/auth.service';
import { environment } from '../../environments/environment';

interface Story {
  id: string;
  title: string;
  content: string;
  category: string;
  author_name: string;
  author_id: string;
  created_at: string;
}

@Component({
  selector: 'app-community',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './community.html',
  styleUrls: ['./community.css'],
  schemas: [CUSTOM_ELEMENTS_SCHEMA]
})
export class CommunityComponent implements OnInit {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  
  isLoggedIn = false;
  showStoryForm = false;
  isLoadingStories = true;
  isSubmittingStory = false;
  storyMessage = '';
  stories: Story[] = [];
  selectedStory: Story | null = null;
  
  newStory = {
    title: '',
    content: '',
    category: ''
  };
  
  ngOnInit(): void {
    this.isLoggedIn = this.auth.isLoggedIn();
    this.loadStories();
  }
  
  loadStories(): void {
    this.isLoadingStories = true;
    this.http.get<{ stories: Story[] }>(`${environment.apiUrl}/community/stories`).subscribe({
      next: (res) => {
        this.stories = res.stories || [];
        this.isLoadingStories = false;
      },
      error: () => {
        // If endpoint doesn't exist yet, show empty state
        this.stories = [];
        this.isLoadingStories = false;
      }
    });
  }
  
  submitStory(): void {
    if (!this.newStory.title || !this.newStory.content) {
      this.storyMessage = 'Please fill in title and content.';
      return;
    }
    
    this.isSubmittingStory = true;
    this.storyMessage = '';
    
    this.http.post<Story>(`${environment.apiUrl}/community/stories`, this.newStory).subscribe({
      next: (story) => {
        this.storyMessage = 'Story submitted successfully! Thank you for sharing.';
        this.stories.unshift(story);
        this.newStory = { title: '', content: '', category: '' };
        this.isSubmittingStory = false;
        setTimeout(() => {
          this.showStoryForm = false;
          this.storyMessage = '';
        }, 2000);
      },
      error: () => {
        this.storyMessage = 'Failed to submit story. Please try again.';
        this.isSubmittingStory = false;
      }
    });
  }
  
  expandStory(story: Story): void {
    this.selectedStory = story;
  }
  
  shareOnSocial(): void {
    const url = encodeURIComponent(window.location.origin);
    const text = encodeURIComponent('Check out Jamaica Care - helping people with disabilities connect with volunteers across Jamaica!');
    
    // Open Twitter share dialog
    window.open(`https://twitter.com/intent/tweet?url=${url}&text=${text}`, '_blank', 'width=550,height=420');
  }
}
