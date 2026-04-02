import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../environments/environment';

interface Message {
  role: 'user' | 'coach';
  content: string;
  timestamp: Date;
}

@Component({
  selector: 'app-ai-coach',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="ai-coach-widget" [class.expanded]="isExpanded" data-testid="ai-coach-widget">
      <!-- Toggle Button -->
      <button 
        class="coach-toggle-btn" 
        (click)="toggleExpanded()"
        [attr.aria-expanded]="isExpanded"
        data-testid="ai-coach-toggle">
        <i class="fas" [ngClass]="isExpanded ? 'fa-times' : 'fa-user-graduate'"></i>
        <span *ngIf="!isExpanded" class="toggle-label">Volunteer Coach</span>
      </button>
      
      <!-- Chat Panel -->
      <div class="coach-panel" *ngIf="isExpanded">
        <div class="coach-header">
          <div class="coach-avatar">
            <i class="fas fa-user-graduate"></i>
          </div>
          <div class="coach-info">
            <h4>Volunteer Coach</h4>
            <span class="status online">Online</span>
          </div>
        </div>
        
        <div class="coach-messages" #messagesContainer>
          <div 
            *ngFor="let msg of messages" 
            class="message"
            [class.user]="msg.role === 'user'"
            [class.coach]="msg.role === 'coach'">
            <div class="message-bubble">
              {{ msg.content }}
            </div>
            <span class="message-time">
              {{ msg.timestamp | date:'shortTime' }}
            </span>
          </div>
          
          <div *ngIf="isLoading" class="message coach">
            <div class="message-bubble typing">
              <span class="dot"></span>
              <span class="dot"></span>
              <span class="dot"></span>
            </div>
          </div>
        </div>
        
        <div class="coach-input">
          <input 
            type="text" 
            [(ngModel)]="inputMessage" 
            (keyup.enter)="sendMessage()"
            placeholder="Ask me anything about volunteering..."
            [disabled]="isLoading"
            data-testid="coach-input">
          <button 
            (click)="sendMessage()" 
            [disabled]="!inputMessage.trim() || isLoading"
            data-testid="coach-send-btn">
            <i class="fas fa-paper-plane"></i>
          </button>
        </div>
        
        <div class="quick-actions">
          <button (click)="askQuickQuestion('How do I get started?')">Getting Started</button>
          <button (click)="askQuickQuestion('How do I earn badges?')">Earn Badges</button>
          <button (click)="askQuickQuestion('What training is required?')">Training</button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .ai-coach-widget {
      position: fixed;
      bottom: 100px;
      right: 20px;
      z-index: 1000;
    }
    
    .coach-toggle-btn {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 20px;
      background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
      color: white;
      border: none;
      border-radius: 30px;
      cursor: pointer;
      font-size: 1rem;
      font-weight: 600;
      box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4);
      transition: all 0.3s ease;
    }
    
    .coach-toggle-btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(139, 92, 246, 0.5);
    }
    
    .ai-coach-widget.expanded .coach-toggle-btn {
      position: absolute;
      top: 10px;
      right: 10px;
      padding: 8px;
      border-radius: 50%;
      width: 36px;
      height: 36px;
      background: rgba(255,255,255,0.2);
    }
    
    .toggle-label {
      white-space: nowrap;
    }
    
    .coach-panel {
      width: 350px;
      height: 500px;
      background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
      border-radius: 20px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      box-shadow: 0 10px 40px rgba(0,0,0,0.3);
    }
    
    .coach-header {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 20px;
      background: rgba(0,0,0,0.2);
    }
    
    .coach-avatar {
      width: 50px;
      height: 50px;
      background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 1.5rem;
      color: white;
    }
    
    .coach-info h4 {
      margin: 0;
      color: white;
      font-size: 1.1rem;
    }
    
    .coach-info .status {
      font-size: 0.75rem;
      color: #10b981;
    }
    
    .coach-info .status::before {
      content: '';
      display: inline-block;
      width: 8px;
      height: 8px;
      background: #10b981;
      border-radius: 50%;
      margin-right: 5px;
    }
    
    .coach-messages {
      flex: 1;
      overflow-y: auto;
      padding: 15px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    
    .message {
      display: flex;
      flex-direction: column;
      max-width: 85%;
    }
    
    .message.user {
      align-self: flex-end;
    }
    
    .message.coach {
      align-self: flex-start;
    }
    
    .message-bubble {
      padding: 12px 16px;
      border-radius: 18px;
      font-size: 0.9rem;
      line-height: 1.4;
    }
    
    .message.user .message-bubble {
      background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
      color: white;
      border-bottom-right-radius: 4px;
    }
    
    .message.coach .message-bubble {
      background: rgba(255,255,255,0.1);
      color: white;
      border-bottom-left-radius: 4px;
    }
    
    .message-time {
      font-size: 0.7rem;
      color: rgba(255,255,255,0.5);
      margin-top: 4px;
      padding: 0 8px;
    }
    
    .message.user .message-time {
      text-align: right;
    }
    
    .typing {
      display: flex;
      gap: 4px;
      padding: 15px 20px;
    }
    
    .typing .dot {
      width: 8px;
      height: 8px;
      background: rgba(255,255,255,0.5);
      border-radius: 50%;
      animation: bounce 1.4s infinite ease-in-out;
    }
    
    .typing .dot:nth-child(1) { animation-delay: 0s; }
    .typing .dot:nth-child(2) { animation-delay: 0.2s; }
    .typing .dot:nth-child(3) { animation-delay: 0.4s; }
    
    @keyframes bounce {
      0%, 80%, 100% { transform: translateY(0); }
      40% { transform: translateY(-8px); }
    }
    
    .coach-input {
      display: flex;
      gap: 10px;
      padding: 15px;
      background: rgba(0,0,0,0.2);
    }
    
    .coach-input input {
      flex: 1;
      padding: 12px 16px;
      border: none;
      border-radius: 25px;
      background: rgba(255,255,255,0.1);
      color: white;
      font-size: 0.9rem;
    }
    
    .coach-input input::placeholder {
      color: rgba(255,255,255,0.5);
    }
    
    .coach-input input:focus {
      outline: none;
      background: rgba(255,255,255,0.15);
    }
    
    .coach-input button {
      width: 45px;
      height: 45px;
      border: none;
      border-radius: 50%;
      background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
      color: white;
      cursor: pointer;
      transition: transform 0.2s;
    }
    
    .coach-input button:hover:not(:disabled) {
      transform: scale(1.05);
    }
    
    .coach-input button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }
    
    .quick-actions {
      display: flex;
      gap: 8px;
      padding: 10px 15px 15px;
      overflow-x: auto;
    }
    
    .quick-actions button {
      padding: 6px 12px;
      border: 1px solid rgba(255,255,255,0.2);
      border-radius: 15px;
      background: transparent;
      color: rgba(255,255,255,0.7);
      font-size: 0.75rem;
      white-space: nowrap;
      cursor: pointer;
      transition: all 0.2s;
    }
    
    .quick-actions button:hover {
      background: rgba(255,255,255,0.1);
      color: white;
    }
    
    @media (max-width: 480px) {
      .ai-coach-widget {
        right: 10px;
        bottom: 80px;
      }
      
      .coach-panel {
        width: calc(100vw - 20px);
        height: 70vh;
      }
    }
  `]
})
export class AiCoachComponent implements OnInit {
  private http = inject(HttpClient);
  
  isExpanded = false;
  isLoading = false;
  inputMessage = '';
  sessionId = ''; // For multi-turn conversations
  messages: Message[] = [];
  
  ngOnInit() {
    // Add welcome message
    this.messages.push({
      role: 'coach',
      content: "Hi! I'm your Volunteer Coach. I'm here to help you on your volunteer journey. Ask me anything about getting started, earning badges, or finding help requests!",
      timestamp: new Date()
    });
  }
  
  toggleExpanded() {
    this.isExpanded = !this.isExpanded;
  }
  
  askQuickQuestion(question: string) {
    this.inputMessage = question;
    this.sendMessage();
  }
  
  sendMessage() {
    if (!this.inputMessage.trim() || this.isLoading) return;
    
    const userMessage = this.inputMessage.trim();
    this.messages.push({
      role: 'user',
      content: userMessage,
      timestamp: new Date()
    });
    
    this.inputMessage = '';
    this.isLoading = true;
    
    // Get conversation history for context
    const history = this.messages.slice(-6).map(m => ({
      role: m.role === 'user' ? 'user' : 'assistant',
      content: m.content
    }));
    
    this.http.post<{ response: string; session_id: string }>(`${environment.apiUrl}/ai/coach`, {
      question: userMessage,
      conversation_history: history,
      session_id: this.sessionId || undefined
    }).subscribe({
      next: (res) => {
        // Store session ID for multi-turn conversations
        if (res.session_id) {
          this.sessionId = res.session_id;
        }
        this.messages.push({
          role: 'coach',
          content: res.response,
          timestamp: new Date()
        });
        this.isLoading = false;
      },
      error: () => {
        this.messages.push({
          role: 'coach',
          content: "I'm having trouble connecting right now. Please try again in a moment!",
          timestamp: new Date()
        });
        this.isLoading = false;
      }
    });
  }
}
