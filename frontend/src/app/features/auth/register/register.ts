// import { SpeechService } from '../../services/speech.service';
import { CommonModule } from '@angular/common';
import { Component, HostListener, OnDestroy, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule,Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { RouterModule } from '@angular/router';

import { AuthService } from '../../../services/auth.service';
import { SpeechService } from '../../../services/speech.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './register.html',
  styleUrls: ['./register.css'],
})
export class RegisterComponent implements OnInit, OnDestroy {
  registerForm!: FormGroup;
  message = '';
  private messageListener?: (event: MessageEvent) => void;
  socialProviders = [
    { id: 'google', label: 'Continue with Google', icon: 'bi-google', enabled: true },
    { id: 'facebook', label: 'Continue with Facebook', icon: 'bi-facebook', enabled: true },
    { id: 'apple', label: 'Continue with Apple', icon: 'bi-apple', enabled: false },
    { id: 'twitter', label: 'Continue with X', icon: 'bi-twitter-x', enabled: false },
  ];

  constructor(
    private fb: FormBuilder,
    private authService: AuthService,
    private router: Router,
    private speech: SpeechService,
  ) {}

  ngOnInit(): void {
    this.registerForm = this.fb.group({
      name: ['', Validators.required],
      email: ['', [Validators.required, Validators.email]],
      phone: [''],
      password: ['', [Validators.required, Validators.minLength(6)]],
      role: ['user', Validators.required],
      disabilityType: [''],
      agreeToTerms: [false, Validators.requiredTrue],
    });

    // 🔊 Speak introduction if visual mode is active
    if (localStorage.getItem('disabilityType') === 'visual') {
      this.speech.speak('Welcome to the registration form. Please fill out the fields carefully.');
    }

    this.messageListener = (event: MessageEvent) => {
      if (!event.data || event.data.type !== 'social-login') {
        return;
      }
      if (!event.data.token) {
        this.message = 'Social login failed. Please try again.';
        return;
      }
      localStorage.setItem('token', event.data.token);
      this.authService.verifyToken().subscribe({
        next: (res) => {
          if (res?.user) {
            localStorage.setItem('user', JSON.stringify(res.user));
          }
          this.router.navigate(['/home']);
        },
        error: () => {
          this.message = 'Social login failed. Please try again.';
        },
      });
    };
    window.addEventListener('message', this.messageListener);
  }

  onSubmit(): void {
    if (this.registerForm.valid) {
      this.authService.register(this.registerForm.value).subscribe({
        next: (res: any) => {
          this.message = 'Registration successful! Redirecting to login.';
          if (localStorage.getItem('disabilityType') === 'visual') {
            this.speech.speak(this.message);
          }
          setTimeout(() => this.router.navigate(['/login']), 2000);
        },
        error: (err: any) => {
          this.message = 'Registration failed. Please try again.';
          if (localStorage.getItem('disabilityType') === 'visual') {
            this.speech.speak(this.message);
          }
        },
      });
    } else {
      this.message = 'Please fill out the form correctly.';
      if (localStorage.getItem('disabilityType') === 'visual') {
        this.speech.speak(this.message);
      }
    }
  }

  socialLogin(provider: string, enabled: boolean): void {
    if (!enabled) {
      this.message = 'This provider is not enabled yet.';
      return;
    }
    this.authService.socialLogin(provider as 'google' | 'facebook' | 'apple' | 'twitter');
  }

  // 🪶 Optional: read any element hovered or focused
  @HostListener('focusin', ['$event'])
  onFocus(event: any) {
    if (localStorage.getItem('disabilityType') === 'visual') {
      const text = event.target.placeholder || event.target.innerText || '';
      if (text) this.speech.speak(text);
    }
  }

  ngOnDestroy(): void {
    if (this.messageListener) {
      window.removeEventListener('message', this.messageListener);
    }
  }
}
