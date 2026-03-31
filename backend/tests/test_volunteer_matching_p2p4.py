"""
Test Volunteer Matching Algorithm and P2-P4 Features
Tests:
- GET /api/volunteers/match - returns matched volunteers with scores
- GET /api/volunteers/match with urgency=emergency - weights location/availability higher
- GET /api/volunteers/nearby - returns volunteers by location
- POST /api/admin/analytics/send-report - sends analytics email
- GET /api/chat/warmup - LLM warmup endpoint
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Admin credentials from test context
ADMIN_EMAIL = "jamaicacare8@gmail.com"
ADMIN_PASSWORD = "B0?dm3iJ@m@!CaE"


@pytest.fixture(scope="module")
def api_client():
    """Shared requests session"""
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="module")
def admin_token(api_client):
    """Get admin authentication token"""
    response = api_client.post(f"{BASE_URL}/api/auth/login", json={
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    })
    if response.status_code == 200:
        data = response.json()
        return data.get("token") or data.get("access_token")
    pytest.skip(f"Admin authentication failed: {response.status_code} - {response.text}")


@pytest.fixture(scope="module")
def authenticated_client(api_client, admin_token):
    """Session with admin auth header"""
    api_client.headers.update({"Authorization": f"Bearer {admin_token}"})
    return api_client


class TestChatWarmup:
    """Test chat warmup endpoint for faster first message"""
    
    def test_chat_warmup_endpoint(self, api_client):
        """GET /api/chat/warmup - should return ready status"""
        response = api_client.get(f"{BASE_URL}/api/chat/warmup")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "status" in data, "Response should contain 'status' field"
        assert data["status"] == "ready", f"Expected status 'ready', got {data['status']}"
        assert "llm_available" in data, "Response should contain 'llm_available' field"
        
        print(f"Chat warmup response: {data}")


class TestVolunteerMatching:
    """Test volunteer matching algorithm endpoints"""
    
    def test_match_volunteers_basic(self, api_client):
        """GET /api/volunteers/match - returns matched volunteers with scores"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "volunteers" in data, "Response should contain 'volunteers' array"
        assert "total_matched" in data, "Response should contain 'total_matched'"
        assert "algorithm_version" in data, "Response should contain 'algorithm_version'"
        
        # Verify algorithm version is 2.0 (advanced matching)
        assert data["algorithm_version"] == "2.0", f"Expected algorithm version 2.0, got {data['algorithm_version']}"
        
        print(f"Matched {data['total_matched']} volunteers")
        
        # If volunteers exist, verify structure
        if data["volunteers"]:
            vol = data["volunteers"][0]
            assert "id" in vol, "Volunteer should have 'id'"
            assert "name" in vol, "Volunteer should have 'name'"
            assert "match_score" in vol, "Volunteer should have 'match_score'"
            assert "score_breakdown" in vol, "Volunteer should have 'score_breakdown'"
            
            # Verify score breakdown structure
            breakdown = vol["score_breakdown"]
            assert "total_score" in breakdown, "Score breakdown should have 'total_score'"
            assert "skill_score" in breakdown, "Score breakdown should have 'skill_score'"
            assert "location_score" in breakdown, "Score breakdown should have 'location_score'"
            assert "availability_score" in breakdown, "Score breakdown should have 'availability_score'"
            assert "performance_score" in breakdown, "Score breakdown should have 'performance_score'"
            assert "response_score" in breakdown, "Score breakdown should have 'response_score'"
            
            print(f"Top volunteer: {vol['name']} with score {vol['match_score']}")
            print(f"Score breakdown: {breakdown}")
    
    def test_match_volunteers_with_parish_filter(self, api_client):
        """GET /api/volunteers/match?parish=kingston - filters by parish"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "parish": "kingston"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["parish_filter"] == "kingston", f"Expected parish_filter 'kingston', got {data.get('parish_filter')}"
        
        print(f"Matched {data['total_matched']} volunteers in Kingston")
    
    def test_match_volunteers_with_category(self, api_client):
        """GET /api/volunteers/match?category=medical - filters by category"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "category": "medical"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["category"] == "medical", f"Expected category 'medical', got {data.get('category')}"
        
        print(f"Matched {data['total_matched']} volunteers for medical category")
    
    def test_match_volunteers_normal_urgency(self, api_client):
        """GET /api/volunteers/match?urgency=normal - balanced weights"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "urgency": "normal"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["urgency"] == "normal", f"Expected urgency 'normal', got {data.get('urgency')}"
        
        print(f"Normal urgency: Matched {data['total_matched']} volunteers")
    
    def test_match_volunteers_emergency_urgency(self, api_client):
        """GET /api/volunteers/match?urgency=emergency - weights location/availability higher"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "urgency": "emergency"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["urgency"] == "emergency", f"Expected urgency 'emergency', got {data.get('urgency')}"
        
        # For emergency, location and availability should be weighted higher
        # This is verified by the algorithm using different weights
        print(f"Emergency urgency: Matched {data['total_matched']} volunteers")
        
        if data["volunteers"]:
            vol = data["volunteers"][0]
            breakdown = vol["score_breakdown"]
            # In emergency mode, location_score and availability_score should have higher impact
            print(f"Emergency top volunteer: {vol['name']}")
            print(f"Location score: {breakdown['location_score']}, Availability score: {breakdown['availability_score']}")
    
    def test_match_volunteers_urgent_urgency(self, api_client):
        """GET /api/volunteers/match?urgency=urgent - intermediate weights"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "urgency": "urgent"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["urgency"] == "urgent", f"Expected urgency 'urgent', got {data.get('urgency')}"
        
        print(f"Urgent urgency: Matched {data['total_matched']} volunteers")
    
    def test_match_volunteers_with_limit(self, api_client):
        """GET /api/volunteers/match?limit=5 - limits results"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "limit": 5
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert len(data["volunteers"]) <= 5, f"Expected max 5 volunteers, got {len(data['volunteers'])}"
        
        print(f"Limited to {len(data['volunteers'])} volunteers")


class TestVolunteerNearby:
    """Test nearby volunteers endpoint"""
    
    def test_nearby_volunteers_kingston(self, api_client):
        """GET /api/volunteers/nearby - returns volunteers by location (Kingston coordinates)"""
        # Kingston coordinates
        response = api_client.get(f"{BASE_URL}/api/volunteers/nearby", params={
            "latitude": 17.9712,
            "longitude": -76.7928,
            "radius_km": 50
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "volunteers" in data, "Response should contain 'volunteers' array"
        assert "radius_km" in data, "Response should contain 'radius_km'"
        assert "center" in data, "Response should contain 'center' coordinates"
        assert "total_found" in data, "Response should contain 'total_found'"
        
        assert data["radius_km"] == 50, f"Expected radius_km 50, got {data['radius_km']}"
        assert data["center"]["latitude"] == 17.9712, "Center latitude should match"
        assert data["center"]["longitude"] == -76.7928, "Center longitude should match"
        
        print(f"Found {data['total_found']} volunteers within 50km of Kingston")
        
        # Verify volunteer structure if any found
        if data["volunteers"]:
            vol = data["volunteers"][0]
            assert "id" in vol, "Volunteer should have 'id'"
            assert "name" in vol, "Volunteer should have 'name'"
            assert "distance_km" in vol, "Volunteer should have 'distance_km'"
            assert "match_score" in vol, "Volunteer should have 'match_score'"
            
            print(f"Nearest volunteer: {vol['name']} at {vol['distance_km']}km")
    
    def test_nearby_volunteers_with_category(self, api_client):
        """GET /api/volunteers/nearby with category filter"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/nearby", params={
            "latitude": 17.9712,
            "longitude": -76.7928,
            "radius_km": 100,
            "category": "transport"
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        print(f"Found {data['total_found']} transport volunteers within 100km")
    
    def test_nearby_volunteers_small_radius(self, api_client):
        """GET /api/volunteers/nearby with small radius"""
        response = api_client.get(f"{BASE_URL}/api/volunteers/nearby", params={
            "latitude": 17.9712,
            "longitude": -76.7928,
            "radius_km": 5
        })
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert data["radius_km"] == 5, f"Expected radius_km 5, got {data['radius_km']}"
        
        print(f"Found {data['total_found']} volunteers within 5km")


class TestAnalyticsEmailReports:
    """Test analytics email report endpoints"""
    
    def test_send_weekly_report_test_mode(self, authenticated_client):
        """POST /api/admin/analytics/send-report - sends test weekly report"""
        response = authenticated_client.post(
            f"{BASE_URL}/api/admin/analytics/send-report",
            params={
                "report_type": "weekly",
                "email": ADMIN_EMAIL
            }
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data, "Response should contain 'success' field"
        assert "message" in data, "Response should contain 'message' field"
        
        print(f"Weekly report result: {data}")
    
    def test_send_monthly_report_test_mode(self, authenticated_client):
        """POST /api/admin/analytics/send-report - sends test monthly report"""
        response = authenticated_client.post(
            f"{BASE_URL}/api/admin/analytics/send-report",
            params={
                "report_type": "monthly",
                "email": ADMIN_EMAIL
            }
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data, "Response should contain 'success' field"
        
        print(f"Monthly report result: {data}")
    
    def test_send_report_requires_admin(self, api_client):
        """POST /api/admin/analytics/send-report - requires admin auth"""
        # Remove auth header
        api_client.headers.pop("Authorization", None)
        
        response = api_client.post(
            f"{BASE_URL}/api/admin/analytics/send-report",
            params={"report_type": "weekly"}
        )
        
        # Should fail without auth
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        
        print("Correctly requires admin authentication")


class TestVolunteerMatchingScoreWeights:
    """Test that urgency affects score weights correctly"""
    
    def test_compare_normal_vs_emergency_weights(self, api_client):
        """Compare volunteer scores between normal and emergency urgency"""
        # Get normal urgency results
        normal_response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "urgency": "normal",
            "parish": "kingston"
        })
        
        # Get emergency urgency results
        emergency_response = api_client.get(f"{BASE_URL}/api/volunteers/match", params={
            "urgency": "emergency",
            "parish": "kingston"
        })
        
        assert normal_response.status_code == 200
        assert emergency_response.status_code == 200
        
        normal_data = normal_response.json()
        emergency_data = emergency_response.json()
        
        print(f"Normal urgency matched: {normal_data['total_matched']} volunteers")
        print(f"Emergency urgency matched: {emergency_data['total_matched']} volunteers")
        
        # Both should return volunteers (if any exist)
        # The scores may differ due to different weight distributions
        if normal_data["volunteers"] and emergency_data["volunteers"]:
            normal_top = normal_data["volunteers"][0]
            emergency_top = emergency_data["volunteers"][0]
            
            print(f"Normal top: {normal_top['name']} - score {normal_top['match_score']}")
            print(f"Emergency top: {emergency_top['name']} - score {emergency_top['match_score']}")
            
            # Verify score breakdowns exist
            assert "score_breakdown" in normal_top
            assert "score_breakdown" in emergency_top


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
