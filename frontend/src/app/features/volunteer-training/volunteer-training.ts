import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../environments/environment';
import { ToastrService } from 'ngx-toastr';

interface TrainingModule {
  id: string;
  title: string;
  description: string;
  duration: string;
  questions: TrainingQuestion[];
}

interface TrainingQuestion {
  id: string;
  question: string;
  options: string[];
  correctAnswer: number;
}

@Component({
  selector: 'app-volunteer-training',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule],
  templateUrl: './volunteer-training.html',
  styleUrl: './volunteer-training.css'
})
export class VolunteerTrainingComponent implements OnInit {
  private http = inject(HttpClient);
  private router = inject(Router);
  private toastr = inject(ToastrService);

  currentStep = 0; // 0 = intro, 1-3 = modules, 4 = quiz, 5 = complete
  currentModule = 0;
  quizAnswers: number[] = [];
  quizSubmitted = false;
  quizScore = 0;
  loading = false;
  verificationStatus = 'not_started'; // not_started, in_progress, completed, verified
  today = new Date();

  modules: TrainingModule[] = [
    {
      id: 'module1',
      title: 'Understanding Disability Etiquette',
      description: 'Learn how to respectfully interact with people who have different abilities.',
      duration: '10 mins',
      questions: [
        {
          id: 'q1',
          question: 'When meeting someone with a disability, you should:',
          options: [
            'Speak loudly and slowly to them',
            'Speak directly to them, not their companion',
            'Avoid eye contact',
            'Immediately offer to help without asking'
          ],
          correctAnswer: 1
        }
      ]
    },
    {
      id: 'module2',
      title: 'Safety & Boundaries',
      description: 'Understanding personal safety and maintaining appropriate boundaries.',
      duration: '15 mins',
      questions: [
        {
          id: 'q2',
          question: 'Before providing physical assistance, you should always:',
          options: [
            'Just start helping immediately',
            'Wait for someone else to help',
            'Ask permission first',
            'Assume they need help'
          ],
          correctAnswer: 2
        }
      ]
    },
    {
      id: 'module3',
      title: 'Jamaica Care Platform Guidelines',
      description: 'How to use the platform effectively and follow community guidelines.',
      duration: '10 mins',
      questions: [
        {
          id: 'q3',
          question: 'When responding to a help request, you should:',
          options: [
            'Share your personal phone number immediately',
            'Communicate through the platform and be clear about what you can offer',
            'Promise to help even if you are not sure you can',
            'Accept all requests without reading them'
          ],
          correctAnswer: 1
        }
      ]
    }
  ];

  quizQuestions: TrainingQuestion[] = [
    {
      id: 'final1',
      question: 'What is the most important thing to do before helping someone?',
      options: ['Start helping immediately', 'Ask if they need help first', 'Call for backup', 'Take photos'],
      correctAnswer: 1
    },
    {
      id: 'final2',
      question: 'If someone declines your offer to help, you should:',
      options: ['Insist on helping', 'Get upset', 'Respect their decision', 'Report them'],
      correctAnswer: 2
    },
    {
      id: 'final3',
      question: 'A verified volunteer badge means:',
      options: [
        'You are paid by Jamaica Care',
        'You have completed training and agreed to guidelines',
        'You can help without permission',
        'You are a government worker'
      ],
      correctAnswer: 1
    },
    {
      id: 'final4',
      question: 'How should you communicate with people who request help?',
      options: [
        'Only through the Jamaica Care platform',
        'Through personal social media',
        'By showing up unannounced',
        'Through third parties'
      ],
      correctAnswer: 0
    },
    {
      id: 'final5',
      question: 'What should you do if you can no longer fulfill a help request?',
      options: [
        'Ignore it',
        'Notify the person through the platform as soon as possible',
        'Wait until the day of',
        'Delete your account'
      ],
      correctAnswer: 1
    }
  ];

  ngOnInit() {
    this.loadVerificationStatus();
  }

  loadVerificationStatus() {
    this.http.get<any>(`${environment.apiUrl}/volunteer/training-status`).subscribe({
      next: (data) => {
        this.verificationStatus = data.status;
        if (data.status === 'verified') {
          this.currentStep = 5;
        }
      },
      error: () => {
        // User not logged in or endpoint not available
      }
    });
  }

  startTraining() {
    this.currentStep = 1;
    this.verificationStatus = 'in_progress';
  }

  nextModule() {
    if (this.currentModule < this.modules.length - 1) {
      this.currentModule++;
      this.currentStep++;
    } else {
      // Move to quiz
      this.currentStep = 4;
      this.quizAnswers = new Array(this.quizQuestions.length).fill(-1);
    }
  }

  previousModule() {
    if (this.currentModule > 0) {
      this.currentModule--;
      this.currentStep--;
    }
  }

  selectAnswer(questionIndex: number, answerIndex: number) {
    this.quizAnswers[questionIndex] = answerIndex;
  }

  submitQuiz() {
    // Check if all questions answered
    if (this.quizAnswers.includes(-1)) {
      this.toastr.warning('Please answer all questions before submitting');
      return;
    }

    this.loading = true;
    
    // Calculate score
    let correct = 0;
    this.quizQuestions.forEach((q, i) => {
      if (this.quizAnswers[i] === q.correctAnswer) {
        correct++;
      }
    });
    
    this.quizScore = Math.round((correct / this.quizQuestions.length) * 100);
    this.quizSubmitted = true;
    
    // Need 80% to pass
    if (this.quizScore >= 80) {
      // Submit to backend for verification
      this.http.post(`${environment.apiUrl}/volunteer/complete-training`, {
        score: this.quizScore,
        answers: this.quizAnswers
      }).subscribe({
        next: () => {
          this.verificationStatus = 'verified';
          this.currentStep = 5;
          this.toastr.success('Congratulations! You are now a verified volunteer!');
        },
        error: () => {
          this.toastr.error('Failed to save verification status');
        },
        complete: () => {
          this.loading = false;
        }
      });
    } else {
      this.loading = false;
      this.toastr.warning('You need 80% or higher to pass. Please try again.');
    }
  }

  retakeQuiz() {
    this.quizSubmitted = false;
    this.quizAnswers = new Array(this.quizQuestions.length).fill(-1);
    this.quizScore = 0;
  }

  goToDashboard() {
    this.router.navigate(['/volunteer-dashboard']);
  }
}
