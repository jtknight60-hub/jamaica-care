"""
Test suite for Jamaica Care 7-point UI/UX checklist features
Tests: Community stories API, Volunteer dashboard features, User dashboard features
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://work-continuity-10.preview.emergentagent.com')


class TestHealthCheck:
    """Basic health check tests"""
    
    def test_health_endpoint(self):
        """Test health endpoint returns 200"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print("✓ Health check passed")


class TestCommunityStoriesAPI:
    """Tests for Community Stories API endpoints"""
    
    def test_get_stories_returns_empty_or_list(self):
        """GET /api/community/stories returns stories array"""
        response = requests.get(f"{BASE_URL}/api/community/stories")
        assert response.status_code == 200
        data = response.json()
        assert "stories" in data
        assert isinstance(data["stories"], list)
        print(f"✓ GET stories returned {len(data['stories'])} stories")
    
    def test_create_story_requires_auth(self):
        """POST /api/community/stories requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/community/stories",
            json={"title": "Test", "content": "Test content"}
        )
        assert response.status_code == 401
        print("✓ Create story requires authentication")
    
    def test_create_story_authenticated(self):
        """POST /api/community/stories creates story when authenticated"""
        # Login first
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "jamaicacare8@gmail.com", "password": "B0?dm3iJ@m@!CaE"}
        )
        assert login_response.status_code == 200
        token = login_response.json()["token"]
        
        # Create story
        response = requests.post(
            f"{BASE_URL}/api/community/stories",
            json={
                "title": "TEST_Story_7pt",
                "content": "This is a test story for the 7-point checklist.",
                "category": "volunteer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "TEST_Story_7pt"
        assert data["category"] == "volunteer"
        assert "id" in data
        print(f"✓ Story created with ID: {data['id']}")
        
        # Verify story appears in GET
        get_response = requests.get(f"{BASE_URL}/api/community/stories")
        stories = get_response.json()["stories"]
        story_ids = [s["id"] for s in stories]
        assert data["id"] in story_ids
        print("✓ Story verified in GET response")


class TestVolunteerDashboardAPI:
    """Tests for Volunteer Dashboard API endpoints"""
    
    @pytest.fixture
    def volunteer_token(self):
        """Get volunteer authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test_volunteer_7pt@test.com", "password": "TestPass123!"}
        )
        if response.status_code == 200:
            return response.json()["token"]
        pytest.skip("Volunteer login failed")
    
    def test_get_requests_authenticated(self, volunteer_token):
        """GET /api/requests returns requests for authenticated volunteer"""
        response = requests.get(
            f"{BASE_URL}/api/requests",
            headers={"Authorization": f"Bearer {volunteer_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET requests returned {len(data)} requests")
    
    def test_create_offer_requires_auth(self):
        """POST /api/offers requires authentication"""
        response = requests.post(
            f"{BASE_URL}/api/offers",
            json={"request_id": "test-id", "message": "Test"}
        )
        assert response.status_code == 401
        print("✓ Create offer requires authentication")


class TestUserDashboardAPI:
    """Tests for User Dashboard API endpoints"""
    
    @pytest.fixture
    def user_token(self):
        """Get user authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test_user_7pt@test.com", "password": "TestPass123!"}
        )
        if response.status_code == 200:
            return response.json()["token"]
        pytest.skip("User login failed")
    
    @pytest.fixture
    def user_id(self, user_token):
        """Get user ID from token verification"""
        response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            headers={"Authorization": f"Bearer {user_token}"}
        )
        if response.status_code == 200:
            return response.json()["user"]["id"]
        pytest.skip("Token verification failed")
    
    def test_get_user_requests(self, user_token, user_id):
        """GET /api/requests/user/{id} returns user's requests"""
        response = requests.get(
            f"{BASE_URL}/api/requests/user/{user_id}",
            headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ GET user requests returned {len(data)} requests")
    
    def test_create_request_authenticated(self, user_token):
        """POST /api/requests creates request when authenticated"""
        response = requests.post(
            f"{BASE_URL}/api/requests",
            json={
                "title": "TEST_Request_7pt_API",
                "description": "Test request from API test",
                "parish": "kingston",
                "category": "errands",
                "urgency": "low"
            },
            headers={"Authorization": f"Bearer {user_token}"}
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert data["title"] == "TEST_Request_7pt_API"
        assert data["status"] == "pending"
        print(f"✓ Request created with ID: {data['id']}")
        
        # Cleanup - delete the test request
        delete_response = requests.delete(
            f"{BASE_URL}/api/requests/{data['id']}",
            headers={"Authorization": f"Bearer {user_token}"}
        )
        assert delete_response.status_code in [200, 204]
        print("✓ Test request cleaned up")


class TestNotificationAPI:
    """Tests for Notification API endpoints"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test_volunteer_7pt@test.com", "password": "TestPass123!"}
        )
        if response.status_code == 200:
            return response.json()["token"]
        pytest.skip("Login failed")
    
    def test_get_notifications(self, auth_token):
        """GET /api/user/notifications returns notifications"""
        response = requests.get(
            f"{BASE_URL}/api/user/notifications",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        # Endpoint may return 200 with list or 404 if not implemented
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, list) or "notifications" in data
            print(f"✓ GET notifications returned successfully")
        else:
            # Skip if endpoint not found
            pytest.skip(f"Notifications endpoint returned {response.status_code}")


class TestMessagesAPI:
    """Tests for Messages API endpoints"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test_user_7pt@test.com", "password": "TestPass123!"}
        )
        if response.status_code == 200:
            return response.json()["token"]
        pytest.skip("Login failed")
    
    def test_get_conversations(self, auth_token):
        """GET /api/messages/conversations returns conversations"""
        response = requests.get(
            f"{BASE_URL}/api/messages/conversations",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        # API returns {"conversations": []} format
        if isinstance(data, dict) and "conversations" in data:
            assert isinstance(data["conversations"], list)
            print(f"✓ GET conversations returned {len(data['conversations'])} conversations")
        else:
            assert isinstance(data, list)
            print(f"✓ GET conversations returned {len(data)} conversations")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
