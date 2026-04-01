"""
Backend tests for Impact Dashboard and Leaderboard APIs
Tests the /api/impact/* and /api/leaderboard/* endpoints
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "testvolunteer@test.com"
TEST_PASSWORD = "Test123!"


class TestAuth:
    """Authentication tests"""
    
    def test_login_success(self):
        """Test successful login with test credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        data = response.json()
        assert "token" in data, "No token in response"
        assert "user" in data, "No user in response"
        assert data["user"]["email"] == TEST_EMAIL
        print(f"Login successful for {TEST_EMAIL}")
        return data["token"]


class TestImpactDashboard:
    """Impact Dashboard API tests"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Authentication failed")
    
    def test_impact_stats_requires_auth(self):
        """Test that /api/impact/stats requires authentication"""
        response = requests.get(f"{BASE_URL}/api/impact/stats")
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("Impact stats correctly requires authentication")
    
    def test_impact_stats_success(self, auth_token):
        """Test successful retrieval of impact stats"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/impact/stats", headers=headers)
        
        assert response.status_code == 200, f"Failed to get impact stats: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert "user" in data, "Missing 'user' in response"
        assert "stats" in data, "Missing 'stats' in response"
        assert "achievements" in data, "Missing 'achievements' in response"
        
        # Verify user data
        user = data["user"]
        assert "id" in user
        assert "name" in user
        assert "parish" in user
        
        # Verify stats data
        stats = data["stats"]
        assert "total_people_helped" in stats
        assert "requests_completed" in stats
        assert "monthly_completions" in stats
        assert "weekly_completions" in stats
        assert "points" in stats
        assert "level" in stats
        assert "badges" in stats
        assert "total_hours" in stats
        assert "rank" in stats
        assert "total_volunteers" in stats
        assert "percentile" in stats
        
        # Verify achievements data
        achievements = data["achievements"]
        assert "is_verified" in achievements
        assert "badge_count" in achievements
        
        print(f"Impact stats retrieved successfully: {stats['total_people_helped']} people helped, {stats['points']} points")
    
    def test_impact_milestones_requires_auth(self):
        """Test that /api/impact/milestones requires authentication"""
        response = requests.get(f"{BASE_URL}/api/impact/milestones")
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
        print("Impact milestones correctly requires authentication")
    
    def test_impact_milestones_success(self, auth_token):
        """Test successful retrieval of milestones"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/impact/milestones", headers=headers)
        
        assert response.status_code == 200, f"Failed to get milestones: {response.text}"
        data = response.json()
        
        # Verify response structure
        assert "milestones" in data, "Missing 'milestones' in response"
        assert "completed_count" in data, "Missing 'completed_count' in response"
        assert "total_count" in data, "Missing 'total_count' in response"
        assert "completion_percentage" in data, "Missing 'completion_percentage' in response"
        
        # Verify milestones array
        milestones = data["milestones"]
        assert isinstance(milestones, list), "Milestones should be a list"
        assert len(milestones) > 0, "Should have at least one milestone"
        
        # Verify milestone structure
        for milestone in milestones:
            assert "id" in milestone
            assert "name" in milestone
            assert "description" in milestone
            assert "target" in milestone
            assert "current" in milestone
            assert "completed" in milestone
            assert "icon" in milestone
        
        print(f"Milestones retrieved: {data['completed_count']}/{data['total_count']} completed")


class TestLeaderboard:
    """Leaderboard API tests"""
    
    def test_leaderboard_public_access(self):
        """Test that leaderboard is publicly accessible"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?limit=10")
        assert response.status_code == 200, f"Leaderboard should be public: {response.text}"
        data = response.json()
        
        assert "leaderboard" in data, "Missing 'leaderboard' in response"
        print(f"Leaderboard accessible: {len(data['leaderboard'])} entries")
    
    def test_leaderboard_structure(self):
        """Test leaderboard response structure"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?limit=10")
        assert response.status_code == 200
        data = response.json()
        
        leaderboard = data.get("leaderboard", [])
        if len(leaderboard) > 0:
            entry = leaderboard[0]
            # Verify entry structure
            assert "rank" in entry, "Missing 'rank' in entry"
            assert "user_id" in entry, "Missing 'user_id' in entry"
            assert "name" in entry, "Missing 'name' in entry"
            assert "points" in entry, "Missing 'points' in entry"
            assert "level" in entry, "Missing 'level' in entry"
            print(f"Leaderboard entry structure verified: {entry['name']} at rank {entry['rank']}")
        else:
            print("Leaderboard is empty - structure test skipped")
    
    def test_leaderboard_filter_by_parish(self):
        """Test filtering leaderboard by parish"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?parish=kingston&limit=10")
        assert response.status_code == 200, f"Parish filter failed: {response.text}"
        data = response.json()
        
        assert "leaderboard" in data
        print(f"Parish filter working: {len(data['leaderboard'])} entries for Kingston")
    
    def test_leaderboard_parish_stats(self):
        """Test parish statistics endpoint"""
        response = requests.get(f"{BASE_URL}/api/leaderboard/parish-stats")
        assert response.status_code == 200, f"Parish stats failed: {response.text}"
        data = response.json()
        
        assert "parish_stats" in data, "Missing 'parish_stats' in response"
        parishes = data["parish_stats"]
        
        if len(parishes) > 0:
            parish = parishes[0]
            assert "parish_name" in parish, "Missing 'parish_name'"
            assert "volunteer_count" in parish, "Missing 'volunteer_count'"
            print(f"Parish stats working: {len(parishes)} parishes")
        else:
            print("No parish stats available - this is expected if no volunteers have parishes set")


class TestAPIHealth:
    """Basic API health checks"""
    
    def test_api_root(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data or "version" in data
        print("API root endpoint working")
    
    def test_health_check(self):
        """Test health check endpoint if available"""
        response = requests.get(f"{BASE_URL}/api/health")
        # Health endpoint might not exist, so we accept 404 as well
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            print("Health check endpoint working")
        else:
            print("Health check endpoint not available (404)")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
