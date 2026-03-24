import { inject } from '@angular/core';
import { CanActivateFn } from '@angular/router';
import { Router } from '@angular/router';

import { AuthService } from '../../services/auth.service';

export const roleGuard = (roles: string[]): CanActivateFn => {
  return () => {
    const auth = inject(AuthService);
    const router = inject(Router);

    const role = auth.getRole();
    if (!auth.isLoggedIn() || !role || !roles.includes(role)) {
      router.navigate(['/login']);
      return false;
    }
    return true;
  };
};
