import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { AuthService } from '../../../services/auth.service';
import { LocationService } from '../../../services/location.service';
import { SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';
import { UserDashboardComponent } from './user-dashboard';

const locationStub = {
  getCurrentLocation: () => Promise.resolve({ lat: 18.0179, lng: -76.8099 }),
};

const userServiceStub = {
  updateLocation: () => of({}),
  getNearbyVolunteers: () => of([]),
};

const socketStub = {
  joinRoom: () => {},
  onLiveLocation: () => of({ lat: 0, lng: 0 }),
};

const authStub = {
  user: { id: 'test-id', role: 'user' },
};

describe('UserDashboardComponent', () => {
  let component: UserDashboardComponent;
  let fixture: ComponentFixture<UserDashboardComponent>;

  beforeEach(async () => {
    (globalThis as any).google = { maps: {} };
    await TestBed.configureTestingModule({
      imports: [UserDashboardComponent],
      providers: [
        provideRouter([]),
        { provide: LocationService, useValue: locationStub },
        { provide: UserService, useValue: userServiceStub },
        { provide: SocketService, useValue: socketStub },
        { provide: AuthService, useValue: authStub },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(UserDashboardComponent);
    component = fixture.componentInstance;
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
