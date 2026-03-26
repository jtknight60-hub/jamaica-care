import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

@Component({
  selector: 'app-review-modal',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="modal-backdrop" *ngIf="isOpen" (click)="close()">
      <div class="review-modal" (click)="$event.stopPropagation()" data-testid="review-modal">
        <button class="close-btn" (click)="close()">
          <i class="fas fa-times"></i>
        </button>
        
        <div class="modal-header">
          <h4>Leave a Review</h4>
          <p class="text-muted mb-0">How was your experience with {{ revieweeName }}?</p>
        </div>
        
        <div class="modal-body">
          <!-- Star Rating -->
          <div class="rating-section">
            <label class="form-label">Rating</label>
            <div class="stars">
              <button 
                *ngFor="let star of [1,2,3,4,5]" 
                class="star-btn"
                [class.active]="star <= rating"
                (click)="rating = star"
                [attr.data-testid]="'star-' + star"
              >
                <i class="fas fa-star"></i>
              </button>
            </div>
            <span class="rating-text">{{ getRatingText() }}</span>
          </div>
          
          <!-- Comment -->
          <div class="comment-section">
            <label class="form-label">Comment (optional)</label>
            <textarea 
              class="form-control"
              [(ngModel)]="comment"
              placeholder="Share your experience..."
              rows="4"
              maxlength="500"
              data-testid="review-comment"
            ></textarea>
            <small class="text-muted">{{ comment.length }}/500 characters</small>
          </div>
          
          <!-- Error Message -->
          <div *ngIf="errorMessage" class="alert alert-danger mt-3">
            {{ errorMessage }}
          </div>
          
          <!-- Success Message -->
          <div *ngIf="successMessage" class="alert alert-success mt-3">
            {{ successMessage }}
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="btn btn-outline-secondary" (click)="close()">Cancel</button>
          <button 
            class="btn btn-primary" 
            [disabled]="rating === 0 || isSubmitting"
            (click)="submitReview()"
            data-testid="submit-review-btn"
          >
            <span *ngIf="!isSubmitting">Submit Review</span>
            <span *ngIf="isSubmitting">
              <i class="fas fa-spinner fa-spin me-1"></i>Submitting...
            </span>
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .modal-backdrop {
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(0, 0, 0, 0.5);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 9999;
      padding: 20px;
    }
    
    .review-modal {
      background: white;
      border-radius: 20px;
      max-width: 480px;
      width: 100%;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
      animation: slideUp 0.3s ease;
      position: relative;
    }
    
    @keyframes slideUp {
      from { transform: translateY(20px); opacity: 0; }
      to { transform: translateY(0); opacity: 1; }
    }
    
    .close-btn {
      position: absolute;
      top: 16px;
      right: 16px;
      background: none;
      border: none;
      color: #94a3b8;
      font-size: 1.2rem;
      cursor: pointer;
      padding: 4px 8px;
    }
    
    .close-btn:hover {
      color: #64748b;
    }
    
    .modal-header {
      padding: 24px 24px 0;
    }
    
    .modal-header h4 {
      color: #1e3a8a;
      margin-bottom: 8px;
    }
    
    .modal-body {
      padding: 24px;
    }
    
    .rating-section {
      text-align: center;
      margin-bottom: 24px;
    }
    
    .rating-section .form-label {
      display: block;
      margin-bottom: 12px;
      font-weight: 600;
      color: #334155;
    }
    
    .stars {
      display: flex;
      justify-content: center;
      gap: 8px;
      margin-bottom: 8px;
    }
    
    .star-btn {
      background: none;
      border: none;
      font-size: 2rem;
      color: #e2e8f0;
      cursor: pointer;
      transition: transform 0.2s, color 0.2s;
      padding: 0;
    }
    
    .star-btn:hover {
      transform: scale(1.1);
    }
    
    .star-btn.active {
      color: #fbbf24;
    }
    
    .rating-text {
      font-size: 0.9rem;
      color: #64748b;
      font-weight: 500;
    }
    
    .comment-section .form-label {
      font-weight: 600;
      color: #334155;
    }
    
    .comment-section textarea {
      border-radius: 12px;
      border: 1px solid #e2e8f0;
      resize: none;
    }
    
    .comment-section textarea:focus {
      border-color: #3b82f6;
      box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    .modal-footer {
      padding: 16px 24px 24px;
      display: flex;
      gap: 12px;
      justify-content: flex-end;
    }
    
    .btn-primary {
      background: linear-gradient(135deg, #3b82f6, #1e40af);
      border: none;
      border-radius: 10px;
      padding: 10px 24px;
      font-weight: 600;
    }
    
    .btn-outline-secondary {
      border-radius: 10px;
      padding: 10px 24px;
    }
  `]
})
export class ReviewModalComponent {
  @Input() isOpen = false;
  @Input() revieweeId = '';
  @Input() revieweeName = '';
  @Input() requestId: string | null = null;
  @Output() closed = new EventEmitter<void>();
  @Output() reviewSubmitted = new EventEmitter<any>();
  
  rating = 0;
  comment = '';
  isSubmitting = false;
  errorMessage = '';
  successMessage = '';
  
  constructor(private http: HttpClient) {}
  
  getRatingText(): string {
    const texts = ['', 'Poor', 'Fair', 'Good', 'Very Good', 'Excellent'];
    return texts[this.rating] || '';
  }
  
  close(): void {
    this.rating = 0;
    this.comment = '';
    this.errorMessage = '';
    this.successMessage = '';
    this.closed.emit();
  }
  
  submitReview(): void {
    if (this.rating === 0) {
      this.errorMessage = 'Please select a rating';
      return;
    }
    
    this.isSubmitting = true;
    this.errorMessage = '';
    
    const reviewData = {
      reviewee_id: this.revieweeId,
      request_id: this.requestId,
      rating: this.rating,
      comment: this.comment || null
    };
    
    this.http.post(`${environment.apiUrl}/reviews`, reviewData)
      .subscribe({
        next: (response) => {
          this.isSubmitting = false;
          this.successMessage = 'Thank you for your review!';
          this.reviewSubmitted.emit(response);
          
          // Close modal after 1.5 seconds
          setTimeout(() => {
            this.close();
          }, 1500);
        },
        error: (err) => {
          this.isSubmitting = false;
          this.errorMessage = err.error?.detail || 'Failed to submit review. Please try again.';
        }
      });
  }
}
