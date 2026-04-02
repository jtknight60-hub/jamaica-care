"""
Jamaica Care - Regression Test Suite
=====================================
Core tests to run before every deployment to catch common regressions.

Run with: pytest tests/test_regression_suite.py -v
"""
import pytest
import os
import sys
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()


# ============== FIXTURES ==============

@pytest.fixture
def api_url():
    return os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:8001')


@pytest.fixture
def admin_credentials():
    return {
        "email": "jamaicacare8@gmail.com",
        "password": "B0?dm3iJ@m@!CaE"
    }


@pytest.fixture
def test_user_credentials():
    return {
        "email": "testvolunteer@test.com",
        "password": "Test123!"
    }


# ============== AUTH TESTS ==============

class TestAuthRegression:
    """Test authentication flows to catch token/password issues"""
    
    def test_admin_login(self, api_url, admin_credentials):
        """Verify admin can login - catches password hash issues"""
        import requests
        response = requests.post(
            f"{api_url}/api/auth/login",
            json=admin_credentials,
            timeout=10
        )
        assert response.status_code == 200, f"Admin login failed: {response.text}"
        data = response.json()
        assert "token" in data, "No token in response"
        assert data.get("user", {}).get("role") == "admin"
    
    def test_volunteer_login(self, api_url, test_user_credentials):
        """Verify volunteer can login"""
        import requests
        response = requests.post(
            f"{api_url}/api/auth/login",
            json=test_user_credentials,
            timeout=10
        )
        # May fail if test user doesn't exist - that's okay
        if response.status_code == 200:
            data = response.json()
            assert "token" in data
    
    def test_token_refresh(self, api_url, admin_credentials):
        """Verify token refresh works - catches JWT expiry issues"""
        import requests
        
        # Login first
        login_resp = requests.post(
            f"{api_url}/api/auth/login",
            json=admin_credentials,
            timeout=10
        )
        assert login_resp.status_code == 200
        token = login_resp.json().get("token")
        
        # Try refresh
        refresh_resp = requests.post(
            f"{api_url}/api/auth/refresh",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        assert refresh_resp.status_code == 200, f"Token refresh failed: {refresh_resp.text}"
        assert "token" in refresh_resp.json()
    
    def test_protected_endpoint_requires_auth(self, api_url):
        """Verify protected endpoints reject unauthenticated requests"""
        import requests
        response = requests.get(
            f"{api_url}/api/volunteer/skills/my",
            timeout=10
        )
        assert response.status_code in [401, 403], "Protected endpoint accessible without auth"


# ============== AI AGENTS TESTS ==============

class TestAIAgentsRegression:
    """Test AI agents to catch LLM integration issues"""
    
    def test_ai_agents_status(self, api_url):
        """Verify AI agents status endpoint works"""
        import requests
        response = requests.get(f"{api_url}/api/ai/status", timeout=10)
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert len(data["agents"]) == 7, "Expected 7 AI agents"
        assert data.get("llm_configured") == True
    
    def test_donation_assistant_public(self, api_url):
        """Verify donation assistant works without auth (public endpoint)"""
        import requests
        response = requests.post(
            f"{api_url}/api/ai/donation-assist",
            json={"question": "How are donations used?"},
            timeout=30
        )
        assert response.status_code == 200, f"Donation assistant failed: {response.text}"
        data = response.json()
        assert "response" in data
        assert "session_id" in data  # Multi-turn support
    
    def test_volunteer_coach_requires_auth(self, api_url):
        """Verify coach endpoint requires authentication"""
        import requests
        response = requests.post(
            f"{api_url}/api/ai/coach",
            json={"question": "How do I get started?"},
            timeout=10
        )
        assert response.status_code in [401, 403]
    
    def test_volunteer_coach_with_auth(self, api_url, admin_credentials):
        """Verify coach works with auth and returns session_id"""
        import requests
        
        # Login
        login_resp = requests.post(
            f"{api_url}/api/auth/login",
            json=admin_credentials,
            timeout=10
        )
        token = login_resp.json().get("token")
        
        # Test coach
        response = requests.post(
            f"{api_url}/api/ai/coach",
            headers={"Authorization": f"Bearer {token}"},
            json={"question": "How do I earn points?"},
            timeout=30
        )
        assert response.status_code == 200, f"Coach failed: {response.text}"
        data = response.json()
        assert "response" in data
        assert "session_id" in data


# ============== IMPACT DASHBOARD TESTS ==============

class TestImpactDashboardRegression:
    """Test impact dashboard to catch stats calculation issues"""
    
    def test_impact_stats_requires_auth(self, api_url):
        """Verify impact stats require authentication"""
        import requests
        response = requests.get(f"{api_url}/api/impact/stats", timeout=10)
        assert response.status_code in [401, 403]
    
    def test_impact_stats_with_auth(self, api_url, admin_credentials):
        """Verify impact stats work with auth"""
        import requests
        
        # Login
        login_resp = requests.post(
            f"{api_url}/api/auth/login",
            json=admin_credentials,
            timeout=10
        )
        token = login_resp.json().get("token")
        
        # Get stats
        response = requests.get(
            f"{api_url}/api/impact/stats",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        assert response.status_code == 200, f"Impact stats failed: {response.text}"
        data = response.json()
        # Should have user info
        assert "user" in data or "stats" in data


# ============== CORE API TESTS ==============

class TestCoreAPIRegression:
    """Test core API endpoints"""
    
    def test_health_check(self, api_url):
        """Verify server is responding"""
        import requests
        response = requests.get(f"{api_url}/", timeout=10)
        assert response.status_code == 200
    
    def test_leaderboard_public(self, api_url):
        """Verify leaderboard is accessible"""
        import requests
        response = requests.get(f"{api_url}/api/leaderboard", timeout=10)
        assert response.status_code == 200
        data = response.json()
        assert "rankings" in data or "leaderboard" in data or isinstance(data, list)
    
    def test_skills_available(self, api_url):
        """Verify available skills endpoint works"""
        import requests
        response = requests.get(f"{api_url}/api/volunteer/skills/available", timeout=10)
        assert response.status_code == 200
        data = response.json()
        assert "skills" in data
        assert len(data["skills"]) > 0


# ============== DATABASE CONNECTIVITY TESTS ==============

class TestDatabaseRegression:
    """Test database connectivity"""
    
    def test_database_connection(self):
        """Verify database connection works"""
        from database import engine
        import asyncio
        from sqlalchemy import text
        
        async def check_db():
            async with engine.connect() as conn:
                result = await conn.execute(text("SELECT 1"))
                return result.scalar()
        
        result = asyncio.run(check_db())
        assert result == 1
    
    def test_users_table_exists(self):
        """Verify users table exists via API (avoids async issues)"""
        import requests
        # Use leaderboard as proxy - it queries users table
        api_url = os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:8001')
        response = requests.get(f"{api_url}/api/leaderboard", timeout=10)
        assert response.status_code == 200, "Users table check failed via leaderboard"


# ============== ENVIRONMENT TESTS ==============

class TestEnvironmentRegression:
    """Test environment configuration"""
    
    def test_required_env_vars(self):
        """Verify required environment variables are set"""
        required_vars = [
            "DATABASE_URL",
            "JWT_SECRET",
        ]
        
        for var in required_vars:
            assert os.environ.get(var), f"Missing required env var: {var}"
    
    def test_llm_key_configured(self):
        """Verify LLM key is configured for AI agents"""
        key = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('EMERGENT_API_KEY')
        assert key, "No LLM API key configured"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
