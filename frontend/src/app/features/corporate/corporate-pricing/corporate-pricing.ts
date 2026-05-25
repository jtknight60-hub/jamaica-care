import { CommonModule } from '@angular/common';
import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { CorporateService, CorporatePlan } from '../../../services/corporate.service';
import { TranslationService } from '../../../services/translation.service';

@Component({
  selector: 'app-corporate-pricing',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  templateUrl: './corporate-pricing.html',
  styleUrls: ['./corporate-pricing.css']
})
export class CorporatePricingComponent implements OnInit {
  private corporateService = inject(CorporateService);
  private cdr = inject(ChangeDetectorRef);
  public translationService = inject(TranslationService);
  
  plans: CorporatePlan[] = [];
  isLoading = true;
  isYearly = false;
  
  ngOnInit(): void {
    this.loadPlans();
  }
  
  loadPlans(): void {
    this.corporateService.getPlans().subscribe({
      next: (res) => {
        this.plans = res.plans || [];
        this.isLoading = false;
        this.cdr.detectChanges();
      },
      error: () => {
        this.isLoading = false;
        this.cdr.detectChanges();
      }
    });
  }
}
