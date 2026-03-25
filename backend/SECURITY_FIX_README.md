# Jamaica Care - Security Fix Instructions

## Critical Security Issues Fixed

Based on Supabase Security Advisor findings, the following security measures have been implemented:

### 1. Row Level Security (RLS) - 9 Tables Fixed
The following tables now have RLS enabled:
- `public.chat_messages`
- `public.users`
- `public.requests`
- `public.offers`
- `public.subscriptions`
- `public.payment_transactions`
- `public.donations`
- `public.volunteer_locations`
- `public.volunteer_stats`

### 2. Sensitive Columns Protection - 3 Tables Fixed
- `public.chat_messages` - Content now restricted to session owners
- `public.payment_transactions` - Only visible to transaction owner
- `public.users` - Password, tokens hidden via secure view

## How to Apply the Database Fix

### Step 1: Open Supabase Dashboard
1. Go to https://supabase.com/dashboard
2. Select your Jamaica-Care project
3. Click on "SQL Editor" in the left sidebar

### Step 2: Run the Migration Script
1. Copy the entire contents of `/app/backend/migrations/security_rls_policies.sql`
2. Paste it into the SQL Editor
3. Click "Run" to execute

### Step 3: Verify RLS is Enabled
Run this query to verify:
```sql
SELECT tablename, rowsecurity 
FROM pg_tables 
WHERE schemaname = 'public' 
AND tablename IN ('users', 'requests', 'offers', 'chat_messages', 
                  'subscriptions', 'payment_transactions', 'donations',
                  'volunteer_locations', 'volunteer_stats');
```

All tables should show `rowsecurity = true`.

### Step 4: Re-run Security Advisor
1. Go to Advisors > Security Advisor
2. Click "Rerun linter"
3. All 12 errors should now be resolved

## Backend Security Measures Added

### Rate Limiting
- Auth endpoints: 10 requests per minute
- API endpoints: 100 requests per minute
- Sensitive operations: 5 requests per minute

### Brute Force Protection
- After 5 failed login attempts: IP blocked for 5 minutes
- Failed attempts tracked per IP address
- Automatic cleanup of old attempts

### Input Sanitization
- HTML/XSS prevention via bleach library
- SQL injection prevention via SQLAlchemy (parameterized queries)
- Email validation before database operations
- Password strength requirements enforced

### Password Requirements
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### Security Headers
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security: max-age=31536000
- Content-Security-Policy: Configured
- Referrer-Policy: strict-origin-when-cross-origin

### Security Logging
- All registration events logged
- All login attempts logged (success and failure)
- Brute force blocks logged
- Logs available in backend logs

## Files Modified/Created

1. `/app/backend/security.py` - New security middleware and utilities
2. `/app/backend/server.py` - Integrated security measures
3. `/app/backend/migrations/security_rls_policies.sql` - Database RLS policies
4. `/app/backend/requirements.txt` - Added bleach library

## Testing the Security

### Test Brute Force Protection
```bash
# After 5 failed login attempts, the 6th will be blocked
curl -X POST $API_URL/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"fake@test.com","password":"wrong"}'
```

### Test Rate Limiting
```bash
# After 10 rapid auth requests, you'll get 429 Too Many Requests
for i in {1..15}; do curl -s -X POST $API_URL/api/auth/login -H "Content-Type: application/json" -d '{"email":"test@test.com","password":"test"}'; done
```

### Test Password Strength
```bash
# Weak password will be rejected
curl -X POST $API_URL/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","email":"test@example.com","password":"weak"}'
# Response: {"detail":"Password must be at least 8 characters long"}
```
