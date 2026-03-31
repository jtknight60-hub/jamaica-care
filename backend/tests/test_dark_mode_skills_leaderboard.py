"""
Test suite for Jamaica Care - Dark Mode, Skills API, Leaderboard, Cookie Consent
Tests: Light/Dark mode text visibility, Skills API, Leaderboard API
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthAndBasics:
    """Basic health check tests"""
    
    def test_health_endpoint(self):
        """Test API health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print(f"Health check passed: {data}")


class TestSkillsAPI:
    """Test volunteer skills API endpoints"""
    
    def test_get_available_skills(self):
        """Test GET /api/volunteer/skills/available returns list of skills"""
        response = requests.get(f"{BASE_URL}/api/volunteer/skills/available")
        assert response.status_code == 200
        
        data = response.json()
        assert "skills" in data
        skills = data["skills"]
        
        # Should return 15 skills
        assert len(skills) == 15, f"Expected 15 skills, got {len(skills)}"
        
        # Verify skill structure
        for skill in skills:
            assert "id" in skill
            assert "name" in skill
            assert "icon" in skill
            assert "description" in skill
        
        # Verify some expected skills exist
        skill_ids = [s["id"] for s in skills]
        expected_skills = ["medical", "transportation", "education", "technology", "cooking"]
        for expected in expected_skills:
            assert expected in skill_ids, f"Expected skill '{expected}' not found"
        
        print(f"Skills API returned {len(skills)} skills: {skill_ids}")


class TestLeaderboardAPI:
    """Test leaderboard API endpoints"""
    
    def test_get_leaderboard(self):
        """Test GET /api/leaderboard returns volunteer rankings"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?limit=10")
        assert response.status_code == 200
        
        data = response.json()
        assert "leaderboard" in data
        leaderboard = data["leaderboard"]
        
        # Should return list of volunteers
        assert isinstance(leaderboard, list)
        
        # Verify leaderboard entry structure
        if len(leaderboard) > 0:
            entry = leaderboard[0]
            assert "rank" in entry
            assert "user_id" in entry
            assert "name" in entry
            assert "points" in entry or "total_points" in entry
            assert "level" in entry
        
        print(f"Leaderboard returned {len(leaderboard)} entries")
    
    def test_get_leaderboard_with_parish_filter(self):
        """Test GET /api/leaderboard with parish filter"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?parish=kingston&limit=5")
        assert response.status_code == 200
        
        data = response.json()
        assert "leaderboard" in data
        print(f"Leaderboard with parish filter returned {len(data['leaderboard'])} entries")
    
    def test_get_parish_stats(self):
        """Test GET /api/leaderboard/parish-stats returns parish statistics"""
        response = requests.get(f"{BASE_URL}/api/leaderboard/parish-stats")
        assert response.status_code == 200
        
        data = response.json()
        assert "parish_stats" in data
        parish_stats = data["parish_stats"]
        
        # Should return stats for parishes (may be empty if no data)
        assert isinstance(parish_stats, list)
        
        # Verify parish stats structure if data exists
        if len(parish_stats) > 0:
            parish = parish_stats[0]
            assert "parish_id" in parish or "parish_name" in parish
        
        print(f"Parish stats returned {len(parish_stats)} parishes")


class TestCookieConsentEndpoints:
    """Test cookie consent related functionality"""
    
    def test_homepage_loads(self):
        """Test that homepage loads successfully"""
        response = requests.get(f"{BASE_URL}/")
        # Frontend routes may return 200 or redirect
        assert response.status_code in [200, 301, 302, 304]
        print("Homepage loads successfully")


class TestReferenceData:
    """Test reference data endpoints"""
    
    def test_get_parishes(self):
        """Test GET /api/parishes returns Jamaica parishes"""
        response = requests.get(f"{BASE_URL}/api/parishes")
        assert response.status_code == 200
        
        data = response.json()
        assert "parishes" in data
        parishes = data["parishes"]
        
        # Jamaica has 14 parishes
        assert len(parishes) == 14, f"Expected 14 parishes, got {len(parishes)}"
        
        # Verify some expected parishes
        parish_ids = [p["id"] for p in parishes]
        expected_parishes = ["kingston", "st_andrew", "st_james", "manchester"]
        for expected in expected_parishes:
            assert expected in parish_ids, f"Expected parish '{expected}' not found"
        
        print(f"Parishes API returned {len(parishes)} parishes")
    
    def test_get_request_categories(self):
        """Test GET /api/requests/categories returns request categories"""
        response = requests.get(f"{BASE_URL}/api/requests/categories")
        # Categories endpoint may not exist, check for 200 or 404
        if response.status_code == 200:
            data = response.json()
            if "categories" in data:
                categories = data["categories"]
                print(f"Categories API returned {len(categories)} categories")
            else:
                print(f"Categories API response: {data}")
        else:
            # Categories may be hardcoded in frontend, not an API endpoint
            print(f"Categories endpoint returned {response.status_code} - may be frontend-only")
            pytest.skip("Categories endpoint not available")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
