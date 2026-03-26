import { Component, Input, OnInit, OnChanges, SimpleChanges } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

interface Review {
  id: string;
  rating: number;
  comment: string | null;
  review_type: string;
  reviewer_name: string;
  reviewer_avatar: string | null;
  created_at: string;
}

@Component({
  selector: 'app-user-reviews',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="reviews-container" data-testid="user-reviews">
      <!-- Summary -->
      <div class="reviews-summary" *ngIf="!loading && totalReviews > 0">
        <div class="average-rating">
          <span class="rating-number">{{ averageRating }}</span>
          <div class="stars-display">
            <i *ngFor="let star of [1,2,3,4,5]" 
               class="fas fa-star"
               [class.active]="star <= averageRating"></i>
          </div>
          <span class="review-count">{{ totalReviews }} review{{ totalReviews !== 1 ? 's' : '' }}</span>
        </div>
      </div>
      
      <!-- Loading State -->
      <div *ngIf="loading" class="loading-state">
        <i class="fas fa-spinner fa-spin"></i> Loading reviews...
      </div>
      
      <!-- No Reviews -->
      <div *ngIf="!loading && totalReviews === 0" class="no-reviews">
        <i class="fas fa-star-half-alt"></i>
        <p>No reviews yet</p>
      </div>
      
      <!-- Reviews List -->
      <div class="reviews-list" *ngIf="!loading && reviews.length > 0">
        <div class="review-card" *ngFor="let review of reviews" data-testid="review-item">
          <div class="review-header">
            <div class="reviewer-info">
              <div class="reviewer-avatar" *ngIf="review.reviewer_avatar">
                <img [src]="review.reviewer_avatar" [alt]="review.reviewer_name">
              </div>
              <div class="reviewer-avatar placeholder" *ngIf="!review.reviewer_avatar">
                {{ review.reviewer_name.charAt(0).toUpperCase() }}
              </div>
              <div class="reviewer-details">
                <span class="reviewer-name">{{ review.reviewer_name }}</span>
                <span class="review-date">{{ formatDate(review.created_at) }}</span>
              </div>
            </div>
            <div class="review-rating">
              <i *ngFor="let star of [1,2,3,4,5]" 
                 class="fas fa-star"
                 [class.active]="star <= review.rating"></i>
            </div>
          </div>
          <p class="review-comment" *ngIf="review.comment">{{ review.comment }}</p>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .reviews-container {
      padding: 16px 0;
    }
    
    .reviews-summary {
      text-align: center;
      padding: 16px;
      background: linear-gradient(135deg, #fef3c7, #fde68a);
      border-radius: 12px;
      margin-bottom: 20px;
    }
    
    .average-rating {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;
    }
    
    .rating-number {
      font-size: 2.5rem;
      font-weight: 700;
      color: #92400e;
    }
    
    .stars-display {
      display: flex;
      gap: 4px;
    }
    
    .stars-display .fa-star {
      color: #e5e7eb;
      font-size: 1.2rem;
    }
    
    .stars-display .fa-star.active {
      color: #f59e0b;
    }
    
    .review-count {
      color: #92400e;
      font-size: 0.9rem;
    }
    
    .loading-state, .no-reviews {
      text-align: center;
      padding: 40px;
      color: #64748b;
    }
    
    .no-reviews i {
      font-size: 2.5rem;
      color: #cbd5e1;
      margin-bottom: 12px;
      display: block;
    }
    
    .reviews-list {
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    
    .review-card {
      background: #f8fafc;
      border-radius: 12px;
      padding: 16px;
      border: 1px solid #e2e8f0;
    }
    
    .review-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 12px;
    }
    
    .reviewer-info {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    
    .reviewer-avatar {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      overflow: hidden;
    }
    
    .reviewer-avatar img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    
    .reviewer-avatar.placeholder {
      background: linear-gradient(135deg, #3b82f6, #1e40af);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
    }
    
    .reviewer-details {
      display: flex;
      flex-direction: column;
    }
    
    .reviewer-name {
      font-weight: 600;
      color: #1e293b;
    }
    
    .review-date {
      font-size: 0.8rem;
      color: #94a3b8;
    }
    
    .review-rating .fa-star {
      color: #e5e7eb;
      font-size: 0.9rem;
    }
    
    .review-rating .fa-star.active {
      color: #f59e0b;
    }
    
    .review-comment {
      color: #475569;
      line-height: 1.6;
      margin: 0;
    }
  `]
})
export class UserReviewsComponent implements OnInit, OnChanges {
  @Input() userId!: string;
  
  reviews: Review[] = [];
  totalReviews = 0;
  averageRating = 0;
  loading = true;
  
  constructor(private http: HttpClient) {}
  
  ngOnInit() {
    if (this.userId) {
      this.loadReviews();
    }
  }
  
  ngOnChanges(changes: SimpleChanges) {
    if (changes['userId'] && this.userId) {
      this.loadReviews();
    }
  }
  
  loadReviews(): void {
    if (!this.userId) {
      this.loading = false;
      return;
    }
    
    this.loading = true;
    
    this.http.get<any>(`${environment.apiUrl}/reviews/user/${this.userId}`)
      .subscribe({
        next: (data) => {
          this.reviews = data.reviews;
          this.totalReviews = data.total_reviews;
          this.averageRating = data.average_rating;
          this.loading = false;
        },
        error: (err) => {
          console.error('Failed to load reviews:', err);
          this.loading = false;
        }
      });
  }
  
  formatDate(dateString: string): string {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: 'numeric' 
    });
  }
}
