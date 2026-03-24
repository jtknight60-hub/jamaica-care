import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap } from '@angular/router';

import { RequestDetails } from './request-details';

const activatedRouteStub = {
  snapshot: {
    paramMap: convertToParamMap({ id: 'test-id' }),
  },
};

describe('RequestDetails', () => {
  let component: RequestDetails;
  let fixture: ComponentFixture<RequestDetails>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RequestDetails],
      providers: [{ provide: ActivatedRoute, useValue: activatedRouteStub }],
    }).compileComponents();

    fixture = TestBed.createComponent(RequestDetails);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
