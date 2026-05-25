// import { SpeechService } from '../../services/speech.service';
import { CommonModule } from '@angular/common';
import { Component, HostListener, OnDestroy, OnInit, inject } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule,Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { RouterModule } from '@angular/router';

import { AuthService } from '../../../services/auth.service';
import { SpeechService } from '../../../services/speech.service';
import { TranslationService } from '../../../services/translation.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './register.html',
  styleUrls: ['./register.css'],
})
export class RegisterComponent implements OnInit, OnDestroy {
  public translationService = inject(TranslationService);
  registerForm!: FormGroup;
  message = '';
  private messageListener?: (event: MessageEvent) => void;
  
  // Password visibility toggles
  showPassword = false;
  showConfirmPassword = false;
  
  // Password requirement checks
  hasMinLength = false;
  hasUppercase = false;
  hasLowercase = false;
  hasNumber = false;
  hasSpecialChar = false;
  passwordsMatch = false;
  
  socialProviders = [
    { id: 'google', label: 'Continue with Google', icon: 'bi-google', enabled: true },
    { id: 'facebook', label: 'Continue with Facebook', icon: 'bi-facebook', enabled: true },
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
      password: ['', [Validators.required, Validators.minLength(8)]],
      confirmPassword: ['', Validators.required],
      role: ['user', Validators.required],
      disabilityType: [''],
      agreeToTerms: [false, Validators.requiredTrue],
    });

    // Listen to password changes to update requirement indicators
    this.registerForm.get('password')?.valueChanges.subscribe(value => {
      this.checkPasswordRequirements(value || '');
    });
    
    // Listen to confirm password changes
    this.registerForm.get('confirmPassword')?.valueChanges.subscribe(() => {
      this.checkPasswordsMatch();
    });
    
    this.registerForm.get('password')?.valueChanges.subscribe(() => {
      this.checkPasswordsMatch();
    });

    // Speak introduction if visual mode is active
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
    // Check password requirements
    if (!this.isPasswordValid()) {
      this.message = 'Please ensure your password meets all requirements and passwords match.';
      if (localStorage.getItem('disabilityType') === 'visual') {
        this.speech.speak(this.message);
      }
      return;
    }
    
    if (this.registerForm.valid) {
      // Remove confirmPassword from the data sent to backend
      const formData = { ...this.registerForm.value };
      delete formData.confirmPassword;
      
      this.authService.register(formData).subscribe({
        next: (res: any) => {
          this.message = 'Registration successful! Redirecting to login.';
          if (localStorage.getItem('disabilityType') === 'visual') {
            this.speech.speak(this.message);
          }
          setTimeout(() => this.router.navigate(['/login']), 2000);
        },
        error: (err: any) => {
          this.message = err.error?.detail || 'Registration failed. Please try again.';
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
  
  checkPasswordRequirements(password: string): void {
    this.hasMinLength = password.length >= 8;
    this.hasUppercase = /[A-Z]/.test(password);
    this.hasLowercase = /[a-z]/.test(password);
    this.hasNumber = /[0-9]/.test(password);
    this.hasSpecialChar = /[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\;'`~]/.test(password);
  }
  
  checkPasswordsMatch(): void {
    const password = this.registerForm.get('password')?.value;
    const confirmPassword = this.registerForm.get('confirmPassword')?.value;
    this.passwordsMatch = password && confirmPassword && password === confirmPassword;
  }
  
  isPasswordValid(): boolean {
    return this.hasMinLength && this.hasUppercase && this.hasLowercase && 
           this.hasNumber && this.hasSpecialChar && this.passwordsMatch;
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
