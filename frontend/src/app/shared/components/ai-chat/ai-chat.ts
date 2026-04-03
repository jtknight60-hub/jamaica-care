import { CommonModule } from '@angular/common';
import { Component, ChangeDetectorRef, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { finalize } from 'rxjs/operators';

import { ChatMessage, ChatService } from '../../../services/chat.service';

@Component({
  selector: 'app-ai-chat',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './ai-chat.html',
  styleUrls: ['./ai-chat.css'],
})
export class AiChatComponent implements OnInit {
  isOpen = false;
  isLoading = false;
  isWarmedUp = false;
  input = '';
  lastUserMessage: string | null = null;
  rateLimitUntil: number | null = null;
  private safetyTimeoutId: number | null = null;
  private fallbackIndex = 0;
  suggestedPrompts: string[] = [
    'How do I request help?',
    'I need a volunteer nearby.',
    'How do I update my profile?',
    'What does the admin dashboard show?',
    'How do I contact Jamaica Care?',
  ];
  private fallbackReplies: string[] = [
    'I can help you get started. Do you want to create a help request or browse offers?',
    'If you need assistance, go to Requests and submit a short title and description.',
    'Volunteers can view open requests and submit an offer to help.',
    'You can update your profile from the Profile page after logging in.',
    'Need support? Use the Contact page and we will respond by email.',
  ];
  messages: ChatMessage[] = [
    { role: 'assistant', content: 'Hi! I am here to help. Ask me about Jamaica Care.' },
  ];

  constructor(
    private chatService: ChatService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    // Only warm up LLM when chat is first opened, not on page load
    // This improves initial page load performance
  }
  
  toggleChat(): void {
    this.isOpen = !this.isOpen;
    // Warm up LLM only when user first opens chat
    if (this.isOpen && !this.isWarmedUp) {
      this.warmUpLLM();
    }
  }

  private warmUpLLM(): void {
    // Send a silent ping to warm up the LLM connection
    // This helps with cold start issues
    this.chatService.warmUp().subscribe({
      next: () => {
        this.isWarmedUp = true;
        console.log('AI Chat: LLM warmed up successfully');
      },
      error: () => {
        // Silent failure - warmup is optional
        console.log('AI Chat: LLM warmup skipped');
      }
    });
  }

  toggle(): void {
    this.isOpen = !this.isOpen;
    this.cdr.detectChanges();
  }

  close(): void {
    this.isOpen = false;
    this.cdr.detectChanges();
  }

  send(): void {
    const trimmed = this.input.trim();
    if (!trimmed || this.isLoading) {
      return;
    }
    this.sendMessage(trimmed, false);
  }

  usePrompt(prompt: string): void {
    if (this.isLoading) {
      return;
    }
    this.sendMessage(prompt, true);
  }

  retry(): void {
    if (!this.lastUserMessage || this.isLoading) {
      return;
    }
    if (this.rateLimitUntil && Date.now() < this.rateLimitUntil) {
      return;
    }
    this.sendMessage(this.lastUserMessage, true);
  }

  private sendMessage(message: string, allowFollowUps: boolean): void {
    this.messages = [...this.messages, { role: 'user', content: message }];
    this.lastUserMessage = message;
    this.input = '';
    this.isLoading = true;
    this.rateLimitUntil = null;
    this.clearSafetyTimeout();
    this.cdr.detectChanges();

    // Safety timeout - 35 seconds to allow for cold starts and retries
    this.safetyTimeoutId = window.setTimeout(() => {
      this.isLoading = false;
      this.messages = [
        ...this.messages,
        {
          role: 'assistant',
          content: 'The assistant is taking too long to respond. Please try again.',
        },
      ];
      this.cdr.detectChanges();
    }, 35000);

    this.chatService
      .sendMessage(message, this.messages)
      .pipe(
        finalize(() => {
          this.isLoading = false;
          this.clearSafetyTimeout();
          this.cdr.detectChanges();
        }),
      )
      .subscribe({
        next: (response) => {
          this.messages = [...this.messages, { role: 'assistant', content: response.reply }];
          this.cdr.detectChanges();
          if (allowFollowUps) {
            const followUps = this.getFollowUps(message);
            if (followUps.length > 0) {
              this.pushAssistantSequence(followUps, 500);
            }
          }
        },
        error: (error) => {
          if (error?.status === 429) {
            this.rateLimitUntil = Date.now() + 30000;
            this.cdr.detectChanges();
            setTimeout(() => {
              this.rateLimitUntil = null;
              this.cdr.detectChanges();
            }, 30000);
            this.messages = [
              ...this.messages,
              {
                role: 'assistant',
                content:
                  'We are being rate limited. Please wait about 30 seconds and try again.',
              },
            ];
            this.cdr.detectChanges();
            if (allowFollowUps) {
              this.pushAssistantSequence(
                [
                  'While we wait, you can still navigate to Requests or Offers from the top menu.',
                  'If you need urgent help, use the Contact page so we can follow up.',
                ],
                600,
              );
            }
          } else if (error?.name === 'TimeoutError' || error?.status === 504) {
            this.messages = [
              ...this.messages,
              {
                role: 'assistant',
                content:
                  'The assistant is taking too long to respond. Please try again in a moment.',
              },
            ];
            this.cdr.detectChanges();
            if (allowFollowUps) {
              this.pushAssistantSequence(this.nextFallbackBatch(), 600);
            } else {
              const fallback = this.nextFallbackBatch()[0];
              if (fallback) {
                this.messages = [...this.messages, { role: 'assistant', content: fallback }];
                this.cdr.detectChanges();
              }
            }
          } else {
            this.messages = [
              ...this.messages,
              {
                role: 'assistant',
                content: 'Sorry, I could not respond right now. Please try again.',
              },
            ];
            this.cdr.detectChanges();
            if (allowFollowUps) {
              this.pushAssistantSequence(this.nextFallbackBatch(), 600);
            } else {
              const fallback = this.nextFallbackBatch()[0];
              if (fallback) {
                this.messages = [...this.messages, { role: 'assistant', content: fallback }];
                this.cdr.detectChanges();
              }
            }
          }
        },
      });
  }

  get isRetryDisabled(): boolean {
    return (
      this.isLoading ||
      (this.rateLimitUntil ? Date.now() < this.rateLimitUntil : false)
    );
  }

  private getFollowUps(message: string): string[] {
    const lower = message.toLowerCase();
    if (lower.includes('request') || lower.includes('help')) {
      return [
        'Go to Requests and click “Submit Request.” Add a short title and description.',
        'After you submit, volunteers can make offers and you can accept or decline.',
      ];
    }
    if (lower.includes('volunteer')) {
      return [
        'Open Volunteer Offers to see requests you can help with.',
        'Send a short message with your offer so the user understands how you can help.',
      ];
    }
    if (lower.includes('contact') || lower.includes('email')) {
      return ['Use the Contact page and include your name and message.'];
    }
    return [];
  }

  private nextFallbackBatch(): string[] {
    const first = this.fallbackReplies[this.fallbackIndex % this.fallbackReplies.length];
    this.fallbackIndex += 1;
    const second = this.fallbackReplies[this.fallbackIndex % this.fallbackReplies.length];
    this.fallbackIndex += 1;
    return [first, second];
  }

  private pushAssistantSequence(lines: string[], delayMs: number): void {
    for (let i = 0; i < lines.length; i += 1) {
      setTimeout(() => {
        this.messages = [...this.messages, { role: 'assistant', content: lines[i] }];
        this.cdr.detectChanges();
      }, delayMs * (i + 1));
    }
  }

  private clearSafetyTimeout(): void {
    if (this.safetyTimeoutId) {
      clearTimeout(this.safetyTimeoutId);
      this.safetyTimeoutId = null;
    }
  }
}
