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
  pendingRecipientId: string | null = null;
  pendingRequestId: string | null = null;
  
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
        this.loadConversationById(params['conversationId']);
      }
    });
    
    // Check for userId query param to start new conversation
    this.route.queryParams.subscribe(params => {
      if (params['userId']) {
        this.startOrContinueConversation(params['userId'], params['requestId']);
      }
    });
  }
  
  loadConversationById(conversationId: string): void {
    // First check if conversation is in the list
    const existing = this.conversations.find(c => c.id === conversationId);
    if (existing) {
      this.selectConversation(existing);
    } else {
      // Load messages directly
      this.loadMessages(conversationId);
    }
  }
  
  startOrContinueConversation(userId: string, requestId?: string): void {
    // Check if we already have a conversation with this user
    const existing = this.conversations.find(c => c.other_user.id === userId);
    if (existing) {
      this.selectConversation(existing);
      return;
    }
    
    // Get user info and create a temporary conversation entry
    this.http.get<any>(`${environment.apiUrl}/users/${userId}`).subscribe({
      next: (user) => {
        // Create a temporary conversation object for the UI
        const tempConv: Conversation = {
          id: 'new',
          other_user: {
            id: userId,
            name: user.name || 'User',
            avatar_url: user.avatar_url || null
          },
          last_message: null,
          last_message_at: null,
          unread_count: 0
        };
        
        this.selectedConversation = tempConv;
        this.messages = [];
        this.pendingRecipientId = userId;
        this.pendingRequestId = requestId || null;
      },
      error: () => {
        // User not found - create placeholder
        this.selectedConversation = {
          id: 'new',
          other_user: {
            id: userId,
            name: 'User',
            avatar_url: null
          },
          last_message: null,
          last_message_at: null,
          unread_count: 0
        };
        this.messages = [];
        this.pendingRecipientId = userId;
        this.pendingRequestId = requestId || null;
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
    if (!this.newMessage.trim()) return;
    
    this.isSending = true;
    const content = this.newMessage;
    this.newMessage = '';
    
    // Determine recipient ID - either from existing conversation or pending new one
    let recipientId: string;
    if (this.pendingRecipientId) {
      recipientId = this.pendingRecipientId;
    } else if (this.selectedConversation) {
      recipientId = this.selectedConversation.other_user.id;
    } else {
      this.isSending = false;
      return;
    }
    
    const payload: any = {
      recipient_id: recipientId,
      content: content
    };
    
    // Include request_id if starting new conversation from a request
    if (this.pendingRequestId) {
      payload.request_id = this.pendingRequestId;
    }
    
    this.http.post<any>(`${environment.apiUrl}/messages`, payload).subscribe({
      next: (res) => {
        // Add message to UI
        this.messages.push({
          id: res.id,
          sender_id: this.currentUserId,
          content: content,
          is_read: false,
          created_at: res.created_at,
          is_mine: true
        });
        
        // If this was a new conversation, update the conversation list
        if (this.pendingRecipientId && res.conversation_id) {
          this.pendingRecipientId = null;
          this.pendingRequestId = null;
          
          if (this.selectedConversation) {
            this.selectedConversation.id = res.conversation_id;
          }
          
          // Reload conversations to get the new one in the list
          this.loadConversations();
        }
        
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
