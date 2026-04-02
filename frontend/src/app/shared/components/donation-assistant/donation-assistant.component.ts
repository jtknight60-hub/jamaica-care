import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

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
          <div *ngFor="let msg of messages" class="message" [class.user]="msg.isUser">
            <div class="bubble">{{ msg.text }}</div>
          </div>
          <div *ngIf="isLoading" class="message">
            <div class="bubble typing">
              <span></span><span></span><span></span>
            </div>
          </div>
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
        <button (click)="askSuggested('Can I donate monthly?')">Monthly giving</button>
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
  `]
})
export class DonationAssistantComponent {
  private http = inject(HttpClient);
  
  question = '';
  isLoading = false;
  sessionId = ''; // For multi-turn conversations
  messages: { text: string; isUser: boolean }[] = [
    { text: "Hi! I'm here to help you understand how your donation makes a difference in Jamaica. What would you like to know?", isUser: false }
  ];
  
  askSuggested(q: string) {
    this.question = q;
    this.askQuestion();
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
