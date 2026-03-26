import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { RouterModule, ActivatedRoute, Router } from '@angular/router';
import { environment } from '../../environments/environment';
import { AuthService } from '../../services/auth.service';

interface Conversation {
  id: string;
  other_user: {
    id: string;
    name: string;
    avatar_url: string | null;
  };
  last_message: string | null;
  last_message_at: string | null;
  unread_count: number;
}

interface Message {
  id: string;
  sender_id: string;
  content: string;
  is_read: boolean;
  created_at: string;
  is_mine: boolean;
}

@Component({
  selector: 'app-messages',
  templateUrl: './messages.html',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  styleUrls: ['./messages.css']
})
export class MessagesComponent implements OnInit {
  private http = inject(HttpClient);
  private route = inject(ActivatedRoute);
  private router = inject(Router);
  private auth = inject(AuthService);
  
  conversations: Conversation[] = [];
  messages: Message[] = [];
  selectedConversation: Conversation | null = null;
  newMessage = '';
  isLoading = true;
  isSending = false;
  currentUserId = '';
  
  ngOnInit(): void {
    this.auth.user$.subscribe(user => {
      if (user) {
        this.currentUserId = user.id;
      }
    });
    this.loadConversations();
    
    // Check if there's a conversation ID in the route
    this.route.params.subscribe(params => {
      if (params['conversationId']) {
        this.selectConversation({ id: params['conversationId'] } as Conversation);
      }
    });
  }
  
  loadConversations(): void {
    this.http.get<{ conversations: Conversation[] }>(`${environment.apiUrl}/messages/conversations`)
      .subscribe({
        next: (res) => {
          this.conversations = res.conversations;
          this.isLoading = false;
        },
        error: () => {
          this.isLoading = false;
        }
      });
  }
  
  selectConversation(conv: Conversation): void {
    this.selectedConversation = conv;
    this.loadMessages(conv.id);
  }
  
  loadMessages(conversationId: string): void {
    this.http.get<{ messages: Message[] }>(`${environment.apiUrl}/messages/conversation/${conversationId}`)
      .subscribe({
        next: (res) => {
          this.messages = res.messages;
          // Mark as read locally
          if (this.selectedConversation) {
            this.selectedConversation.unread_count = 0;
          }
          // Scroll to bottom
          setTimeout(() => this.scrollToBottom(), 100);
        }
      });
  }
  
  sendMessage(): void {
    if (!this.newMessage.trim() || !this.selectedConversation) return;
    
    this.isSending = true;
    const content = this.newMessage;
    this.newMessage = '';
    
    // Get recipient ID from the conversation
    const recipientId = this.selectedConversation.other_user.id;
    
    this.http.post<any>(`${environment.apiUrl}/messages`, {
      recipient_id: recipientId,
      content: content
    }).subscribe({
      next: (res) => {
        this.messages.push({
          id: res.id,
          sender_id: this.currentUserId,
          content: content,
          is_read: false,
          created_at: res.created_at,
          is_mine: true
        });
        this.isSending = false;
        setTimeout(() => this.scrollToBottom(), 100);
      },
      error: () => {
        this.newMessage = content;
        this.isSending = false;
      }
    });
  }
  
  scrollToBottom(): void {
    const container = document.querySelector('.messages-list');
    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  }
  
  formatTime(dateStr: string): string {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    
    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
    if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
    
    return date.toLocaleDateString('en-JM', { month: 'short', day: 'numeric' });
  }
  
  getInitials(name: string): string {
    return name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
  }
  
  isMobile(): boolean {
    return window.innerWidth < 768;
  }
}
