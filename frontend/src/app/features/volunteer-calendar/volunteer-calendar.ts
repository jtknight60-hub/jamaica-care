import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { environment } from '../../environments/environment';
import { ToastrService } from 'ngx-toastr';

interface AvailabilitySlot {
  id?: string;
  day_of_week: number;
  start_time: string;
  end_time: string;
  is_available: boolean;
}

@Component({
  selector: 'app-volunteer-calendar',
  templateUrl: './volunteer-calendar.html',
  standalone: true,
  imports: [CommonModule, FormsModule],
  styleUrls: ['./volunteer-calendar.css']
})
export class VolunteerCalendarComponent implements OnInit {
  private http = inject(HttpClient);
  private toastr = inject(ToastrService);
  
  days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  timeSlots = this.generateTimeSlots();
  
  availability: AvailabilitySlot[] = [];
  selectedSlots: { [key: string]: boolean } = {};
  isLoading = true;
  isSaving = false;
  
  ngOnInit(): void {
    this.loadAvailability();
  }
  
  generateTimeSlots(): string[] {
    const slots: string[] = [];
    for (let hour = 6; hour <= 22; hour++) {
      slots.push(`${hour.toString().padStart(2, '0')}:00`);
    }
    return slots;
  }
  
  loadAvailability(): void {
    this.http.get<{ availability: AvailabilitySlot[] }>(`${environment.apiUrl}/volunteer/availability`)
      .subscribe({
        next: (res) => {
          this.availability = res.availability;
          // Populate selected slots
          this.availability.forEach(slot => {
            if (slot.is_available) {
              const key = `${slot.day_of_week}-${slot.start_time}`;
              this.selectedSlots[key] = true;
            }
          });
          this.isLoading = false;
        },
        error: () => {
          this.isLoading = false;
        }
      });
  }
  
  toggleSlot(dayIndex: number, time: string): void {
    const key = `${dayIndex}-${time}`;
    this.selectedSlots[key] = !this.selectedSlots[key];
  }
  
  isSlotSelected(dayIndex: number, time: string): boolean {
    return this.selectedSlots[`${dayIndex}-${time}`] || false;
  }
  
  selectFullDay(dayIndex: number): void {
    const daySelected = this.isDayFullySelected(dayIndex);
    this.timeSlots.forEach(time => {
      this.selectedSlots[`${dayIndex}-${time}`] = !daySelected;
    });
  }
  
  isDayFullySelected(dayIndex: number): boolean {
    return this.timeSlots.every(time => this.selectedSlots[`${dayIndex}-${time}`]);
  }
  
  clearAll(): void {
    this.selectedSlots = {};
  }
  
  saveAvailability(): void {
    this.isSaving = true;
    
    // Convert selected slots to API format
    const slots: AvailabilitySlot[] = [];
    
    Object.keys(this.selectedSlots).forEach(key => {
      if (this.selectedSlots[key]) {
        const [day, time] = key.split('-');
        const dayIndex = parseInt(day);
        
        // Calculate end time (1 hour later)
        const startHour = parseInt(time.split(':')[0]);
        const endTime = `${(startHour + 1).toString().padStart(2, '0')}:00`;
        
        slots.push({
          day_of_week: dayIndex,
          start_time: time,
          end_time: endTime,
          is_available: true
        });
      }
    });
    
    this.http.post<{ success: boolean }>(`${environment.apiUrl}/volunteer/availability`, slots)
      .subscribe({
        next: () => {
          this.isSaving = false;
          this.toastr.success('Availability saved successfully!');
        },
        error: () => {
          this.isSaving = false;
          this.toastr.error('Failed to save availability');
        }
      });
  }
  
  getSelectedCount(): number {
    return Object.values(this.selectedSlots).filter(v => v).length;
  }
}
