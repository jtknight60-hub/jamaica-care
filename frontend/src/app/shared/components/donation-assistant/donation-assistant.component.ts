import { Component, inject, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

interface DonationSuggestion {
  suggested_amount: number;
  reason: string;
  impact: string;
  alternatives: number[];
  monthly_option: boolean;
}

@Component({
  selector: 'app-donation-assistant',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="donation-assistant" data-testid="donation-assistant">
      <div class="assistant-header">
        <div class="assistant-icon">
          <i class="fas fa-hand-holding-heart"></i>
        </div>
        <div>
          <h4>Donation Assistant</h4>
          <p>I can help answer your questions about donating</p>
        </div>
      </div>
      
      <div class="chat-area">
        <div class="messages">
          <div *ngFor="let msg of messages" class="message" [class.user]="msg.isUser" [class.suggestion]="msg.isSuggestion">
            <div class="bubble" [innerHTML]="msg.text"></div>
          </div>
          <div *ngIf="isLoading" class="message">
            <div class="bubble typing">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
        
        <!-- Suggestion Card -->
        <div *ngIf="currentSuggestion" class="suggestion-card" data-testid="suggestion-card">
          <div class="suggestion-header">
            <i class="fas fa-lightbulb"></i>
            <span>Personalized Suggestion</span>
          </div>
          <div class="suggestion-amount">
            <span class="currency">$</span>
            <span class="amount">{{ currentSuggestion.suggested_amount }}</span>
          </div>
          <p class="suggestion-reason">{{ currentSuggestion.reason }}</p>
          <p class="suggestion-impact"><i class="fas fa-heart"></i> {{ currentSuggestion.impact }}</p>
          <div class="suggestion-alternatives">
            <span>Other options:</span>
            <button *ngFor="let alt of currentSuggestion.alternatives" 
                    (click)="selectAmount(alt)" 
                    class="alt-btn">\${{ alt }}</button>
          </div>
          <button class="apply-btn" (click)="selectAmount(currentSuggestion.suggested_amount)" data-testid="apply-suggestion-btn">
            <i class="fas fa-check"></i> Use This Amount
          </button>
        </div>
        
        <div class="input-area">
          <input 
            type="text" 
            [(ngModel)]="question"
            (keyup.enter)="askQuestion()"
            placeholder="Ask about donations, impact, or how to help..."
            [disabled]="isLoading">
          <button (click)="askQuestion()" [disabled]="!question.trim() || isLoading">
            <i class="fas fa-paper-plane"></i>
          </button>
        </div>
      </div>
      
      <div class="suggested-questions">
        <button (click)="askSuggested('How are donations used?')">How are donations used?</button>
        <button (click)="askSuggested('What is the impact of my donation?')">Impact of my donation</button>
        <button (click)="getSuggestion()" class="suggest-btn" data-testid="get-suggestion-btn">
          <i class="fas fa-magic"></i> Suggest Amount
        </button>
      </div>
    </div>
  `,
  styles: [`
    .donation-assistant {
      background: white;
      border-radius: 16px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.1);
      overflow: hidden;
      max-width: 400px;
    }
    
    .assistant-header {
      display: flex;
      align-items: center;
      gap: 15px;
      padding: 20px;
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
    }
    
    .assistant-icon {
      width: 50px;
      height: 50px;
      background: rgba(255,255,255,0.2);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.5rem;
    }
    
    .assistant-header h4 {
      margin: 0;
      font-size: 1.1rem;
    }
    
    .assistant-header p {
      margin: 5px 0 0;
      font-size: 0.85rem;
      opacity: 0.9;
    }
    
    .chat-area {
      padding: 20px;
    }
    
    .messages {
      max-height: 250px;
      overflow-y: auto;
      margin-bottom: 15px;
    }
    
    .message {
      margin-bottom: 12px;
    }
    
    .message.user {
      text-align: right;
    }
    
    .bubble {
      display: inline-block;
      padding: 10px 15px;
      border-radius: 18px;
      max-width: 80%;
      font-size: 0.9rem;
      line-height: 1.4;
    }
    
    .message:not(.user) .bubble {
      background: #f1f5f9;
      color: #1e293b;
    }
    
    .message.user .bubble {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
    }
    
    .typing {
      display: flex;
      gap: 4px;
      padding: 12px 18px;
    }
    
    .typing span {
      width: 8px;
      height: 8px;
      background: #94a3b8;
      border-radius: 50%;
      animation: typing 1.4s infinite ease-in-out;
    }
    
    .typing span:nth-child(2) { animation-delay: 0.2s; }
    .typing span:nth-child(3) { animation-delay: 0.4s; }
    
    @keyframes typing {
      0%, 80%, 100% { transform: translateY(0); }
      40% { transform: translateY(-6px); }
    }
    
    .input-area {
      display: flex;
      gap: 10px;
    }
    
    .input-area input {
      flex: 1;
      padding: 12px 16px;
      border: 1px solid #e2e8f0;
      border-radius: 25px;
      font-size: 0.9rem;
    }
    
    .input-area input:focus {
      outline: none;
      border-color: #10b981;
    }
    
    .input-area button {
      width: 44px;
      height: 44px;
      border: none;
      border-radius: 50%;
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
      cursor: pointer;
    }
    
    .input-area button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }
    
    .suggested-questions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 0 20px 20px;
    }
    
    .suggested-questions button {
      padding: 6px 12px;
      border: 1px solid #e2e8f0;
      border-radius: 15px;
      background: white;
      color: #64748b;
      font-size: 0.75rem;
      cursor: pointer;
      transition: all 0.2s;
    }
    
    .suggested-questions button:hover {
      border-color: #10b981;
      color: #10b981;
    }
    
    .suggest-btn {
      background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
      color: white !important;
      border: none !important;
    }
    
    .suggest-btn:hover {
      background: linear-gradient(135deg, #d97706 0%, #b45309 100%) !important;
      transform: scale(1.02);
    }
    
    /* Suggestion Card Styles */
    .suggestion-card {
      margin: 15px 0;
      padding: 15px;
      background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
      border-radius: 12px;
      border: 1px solid #10b981;
    }
    
    .suggestion-header {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #059669;
      font-weight: 600;
      margin-bottom: 10px;
    }
    
    .suggestion-amount {
      text-align: center;
      margin: 15px 0;
    }
    
    .suggestion-amount .currency {
      font-size: 1.5rem;
      color: #059669;
      vertical-align: top;
    }
    
    .suggestion-amount .amount {
      font-size: 3rem;
      font-weight: 700;
      color: #047857;
    }
    
    .suggestion-reason {
      font-size: 0.9rem;
      color: #065f46;
      text-align: center;
      margin-bottom: 10px;
    }
    
    .suggestion-impact {
      font-size: 0.85rem;
      color: #047857;
      text-align: center;
      background: white;
      padding: 8px;
      border-radius: 8px;
      margin-bottom: 12px;
    }
    
    .suggestion-alternatives {
      display: flex;
      align-items: center;
      gap: 8px;
      justify-content: center;
      margin-bottom: 12px;
      font-size: 0.8rem;
      color: #065f46;
    }
    
    .alt-btn {
      padding: 4px 10px;
      border: 1px solid #10b981;
      border-radius: 12px;
      background: white;
      color: #059669;
      font-size: 0.8rem;
      cursor: pointer;
    }
    
    .alt-btn:hover {
      background: #10b981;
      color: white;
    }
    
    .apply-btn {
      width: 100%;
      padding: 10px;
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: white;
      border: none;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.2s;
    }
    
    .apply-btn:hover {
      transform: scale(1.02);
    }
    
    /* Dark mode */
    :host-context([data-theme="dark"]) .donation-assistant {
      background: #1e293b;
    }
    
    :host-context([data-theme="dark"]) .message:not(.user) .bubble {
      background: #334155;
      color: #f1f5f9;
    }
    
    :host-context([data-theme="dark"]) .input-area input {
      background: #334155;
      border-color: #475569;
      color: white;
    }
    
    :host-context([data-theme="dark"]) .suggested-questions button {
      background: #334155;
      border-color: #475569;
      color: #94a3b8;
    }
    
    :host-context([data-theme="dark"]) .suggestion-card {
      background: linear-gradient(135deg, #064e3b 0%, #065f46 100%);
      border-color: #10b981;
    }
    
    :host-context([data-theme="dark"]) .suggestion-header,
    :host-context([data-theme="dark"]) .suggestion-reason,
    :host-context([data-theme="dark"]) .suggestion-alternatives {
      color: #d1fae5;
    }
    
    :host-context([data-theme="dark"]) .suggestion-impact {
      background: #1e293b;
      color: #10b981;
    }
  `]
})
export class DonationAssistantComponent {
  private http = inject(HttpClient);
  
  @Output() amountSelected = new EventEmitter<number>();
  
  question = '';
  isLoading = false;
  sessionId = ''; // For multi-turn conversations
  currentSuggestion: DonationSuggestion | null = null;
  messages: { text: string; isUser: boolean; isSuggestion?: boolean }[] = [
    { text: "Hi! I'm here to help you understand how your donation makes a difference in Jamaica. What would you like to know?", isUser: false }
  ];
  
  askSuggested(q: string) {
    this.question = q;
    this.askQuestion();
  }
  
  getSuggestion() {
    this.isLoading = true;
    
    // Build context from conversation
    const conversationContext = this.messages
      .map(m => `${m.isUser ? 'Donor' : 'Assistant'}: ${m.text}`)
      .join('\n');
    
    this.http.post<{ suggestion: DonationSuggestion; session_id: string }>(`${environment.apiUrl}/ai/donation-suggest`, {
      conversation_context: conversationContext,
      session_id: this.sessionId || undefined
    }).subscribe({
      next: (res) => {
        if (res.session_id) {
          this.sessionId = res.session_id;
        }
        this.currentSuggestion = res.suggestion;
        this.messages.push({ 
          text: `Based on our conversation, I recommend <strong>$${res.suggestion.suggested_amount}</strong>. ${res.suggestion.reason}`, 
          isUser: false,
          isSuggestion: true
        });
        this.isLoading = false;
      },
      error: () => {
        this.messages.push({ 
          text: "I couldn't generate a suggestion right now. A $25 donation is always a great choice - it can provide transportation for someone in need!", 
          isUser: false 
        });
        this.isLoading = false;
      }
    });
  }
  
  selectAmount(amount: number) {
    this.amountSelected.emit(amount);
    this.currentSuggestion = null;
    this.messages.push({ 
      text: `Great choice! $${amount} will make a real difference. Click the donation button above to proceed.`, 
      isUser: false 
    });
  }
  
  askQuestion() {
    if (!this.question.trim() || this.isLoading) return;
    
    const q = this.question.trim();
    this.messages.push({ text: q, isUser: true });
    this.question = '';
    this.isLoading = true;
    
    this.http.post<{ response: string; session_id: string }>(`${environment.apiUrl}/ai/donation-assist`, {
      question: q,
      session_id: this.sessionId || undefined
    }).subscribe({
      next: (res) => {
        // Store session ID for multi-turn conversations
        if (res.session_id) {
          this.sessionId = res.session_id;
        }
        this.messages.push({ text: res.response, isUser: false });
        this.isLoading = false;
      },
      error: () => {
        this.messages.push({ 
          text: "I'm having trouble connecting. Your donations help us support volunteers and community members across Jamaica. Please try again!", 
          isUser: false 
        });
        this.isLoading = false;
      }
    });
  }
}
