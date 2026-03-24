import { ComponentFixture, TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { HelpRequestService } from '../../../services/help-request.service';
import { LocationService } from '../../../services/location.service';
import { OfferService } from '../../../services/offer.service';
import { SocketService } from '../../../services/socket.service';
import { UserService } from '../../../services/user.service';
import { VolunteerDashboardComponent } from './volunteer-dashboard';

const helpRequestStub = {
  getHelpRequests: () => of([]),
};

const offerStub = {
  createOffer: () => of({}),
};

const locationStub = {
  watchLocation: () => {},
};

const socketStub = {
  joinRoom: () => {},
  sendLocation: () => {},
};

const userServiceStub = {
  updateLocation: () => of({}),
};

describe('VolunteerDashboardComponent', () => {
  let component: VolunteerDashboardComponent;
  let fixture: ComponentFixture<VolunteerDashboardComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [VolunteerDashboardComponent],
      providers: [
        { provide: HelpRequestService, useValue: helpRequestStub },
        { provide: OfferService, useValue: offerStub },
        { provide: LocationService, useValue: locationStub },
        { provide: SocketService, useValue: socketStub },
        { provide: UserService, useValue: userServiceStub },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(VolunteerDashboardComponent);
    component = fixture.componentInstance;
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
