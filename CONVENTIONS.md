# Jamaica Care - Development Conventions

This document outlines coding conventions and rules learned from production issues. **Follow these strictly to avoid regressions.**

---

## 1. Environment Variables

### ❌ NEVER do this:
```python
# At module level - will fail if .env not loaded yet
DATABASE_URL = os.environ.get("DATABASE_URL")
```

### ✅ ALWAYS do this:
```python
# Inside functions - evaluated at runtime
def get_db_url():
    return os.environ.get("DATABASE_URL")

# Or use load_dotenv at the top of the file
from dotenv import load_dotenv
load_dotenv()
```

### Rule: Evaluate env vars dynamically inside functions, not at module import time.

---

## 2. Angular CSS Theming

### ❌ NEVER do this (won't work due to ViewEncapsulation):
```css
[data-theme="light"] .my-element {
    color: black;
}
```

### ✅ ALWAYS do this:
```css
:host-context([data-theme="light"]) .my-element {
    color: black;
}

:host-context([data-theme="dark"]) .my-element {
    color: white;
}
```

### Rule: Use `:host-context()` for theme-aware CSS in Angular components.

---

## 3. MongoDB / SQLAlchemy ObjectId Handling

### ❌ NEVER do this:
```python
# ObjectId is not JSON serializable
return {"user": db_result}
```

### ✅ ALWAYS do this:
```python
# Exclude _id or convert to string
result = await db.execute(select(User).where(User.id == user_id))
user = result.scalar_one()
return {"user": {"id": user.id, "name": user.name}}  # Return only needed fields
```

### Rule: Always exclude `_id` from MongoDB responses or convert ObjectIds to strings.

---

## 4. API Route Prefixes

### ❌ NEVER do this:
```python
# Internal routes without /api prefix
@router.get("/users/profile")
```

### ✅ ALWAYS do this:
```python
# All routes must use /api prefix for Kubernetes ingress
@router.get("/api/users/profile")
# Or use router prefix
router = APIRouter(prefix="/api/users")
```

### Rule: All backend API routes must be prefixed with `/api/` for proper routing.

---

## 5. Password Hashing

### Current Admin Password: `B0?dm3iJ@m@!CaE`
### Email: `jamaicacare8@gmail.com`

### ❌ NEVER do this:
```python
# Don't change admin password without explicit user request
user.password_hash = generate_hash("new_password")
```

### ✅ ALWAYS do this:
```python
# Only change passwords through proper reset flows
# Verify with user before any admin password changes
```

### Rule: Never modify admin credentials without explicit user confirmation.

---

## 6. Session IDs for AI Agents

### ❌ NEVER do this:
```python
# No session tracking
response = await llm.send_message(user_message)
```

### ✅ ALWAYS do this:
```python
# Track sessions for multi-turn conversations
session_id = request.session_id or f"agent_{user_id}"
response = await call_llm(system_prompt, user_message, session_id=session_id)
return {"response": response, "session_id": session_id}
```

### Rule: Always return session_id for conversational AI agents.

---

## 7. Frontend API Calls

### ❌ NEVER do this:
```typescript
// Hardcoded URLs
fetch('http://localhost:8001/api/users')
```

### ✅ ALWAYS do this:
```typescript
// Use environment config
import { environment } from '../environments/environment';
fetch(`${environment.apiUrl}/users`)
```

### Rule: Always use `environment.apiUrl` for API calls.

---

## 8. Testing Requirements

### Before any PR/deployment:
1. Run regression tests: `pytest tests/test_regression_suite.py -v`
2. Test auth flow (login → token refresh)
3. Test AI agents (donation assistant is public, others require auth)
4. Verify light/dark mode styling

### After fixing bugs:
1. Add test case to prevent regression
2. Document the fix in this file if it's a pattern

---

## 9. WebSocket Endpoints

### Frontend expects: `/api/ws/notifications/{user_id}`
### Backend must provide both:
- `/ws/{user_id}` (legacy)
- `/api/ws/notifications/{user_id}` (frontend)

### Rule: WebSocket endpoints must match frontend expectations with `/api` prefix.

---

## 10. Error Handling

### ❌ NEVER do this:
```python
# Silent failures
except Exception:
    pass
```

### ✅ ALWAYS do this:
```python
# Log errors with context
except Exception as e:
    logger.error(f"Operation failed for user {user_id}: {e}")
    raise HTTPException(status_code=500, detail="Operation failed")
```

### Rule: Always log errors with context before re-raising or returning.

---

## Quick Reference

| Issue | Solution |
|-------|----------|
| Env var undefined | Use `load_dotenv()` or evaluate in function |
| CSS theme not working | Use `:host-context()` |
| ObjectId not serializable | Exclude `_id` or convert to string |
| API 404 | Check `/api` prefix |
| Auth failing | Check password hash, token expiry |
| AI not responding | Check session_id, LLM key |
| WebSocket 403 | Use `/api/ws/notifications/{id}` |

---

*Last updated: April 2, 2026*
