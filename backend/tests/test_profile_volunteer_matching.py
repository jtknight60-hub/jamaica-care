"""
Tests for profile photo cropping and parish-based volunteer matching features
"""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://b2a8a7ed-86c1-4a88-b407-9127a2928440.preview.emergentagent.com')

# Test credentials
ADMIN_EMAIL = "admin@jamaicacare.com"
ADMIN_PASSWORD = "admin123"
TEST_REQUEST_ID = "1b58ecfa-51f4-46bd-8537-33d31c0a16ec"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    if response.status_code == 200:
        return response.json().get("token")
    pytest.skip("Authentication failed")


@pytest.fixture
def auth_headers(auth_token):
    """Get headers with authentication"""
    return {"Authorization": f"Bearer {auth_token}", "Content-Type": "application/json"}


class TestHealthCheck:
    """Basic health check"""
    
    def test_health_endpoint(self):
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


class TestProfileAPI:
    """Profile endpoints for avatar upload"""
    
    def test_get_profile(self, auth_headers):
        """Test GET /api/users/profile returns user data with is_verified and parish fields"""
        response = requests.get(f"{BASE_URL}/api/users/profile", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "name" in data
        assert "email" in data
        assert "role" in data
        assert "is_verified" in data
        assert "parish" in data
        print(f"Profile data: id={data['id']}, name={data['name']}, parish={data.get('parish')}")
    
    def test_avatar_upload_invalid_type(self, auth_headers):
        """Test avatar upload rejects invalid file types"""
        headers = {"Authorization": auth_headers["Authorization"]}
        # Create a fake text file
        files = {"file": ("test.txt", b"This is not an image", "text/plain")}
        response = requests.post(f"{BASE_URL}/api/users/avatar", headers=headers, files=files)
        assert response.status_code == 400
        assert "Invalid file type" in response.json().get("detail", "")
        print("Avatar upload correctly rejected invalid file type")
    
    def test_avatar_upload_valid_png(self, auth_headers):
        """Test avatar upload accepts valid PNG image"""
        headers = {"Authorization": auth_headers["Authorization"]}
        # Create a minimal valid PNG image (1x1 transparent pixel)
        png_data = bytes([
            0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
            0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52,  # IHDR chunk
            0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01,  # 1x1 dimensions
            0x08, 0x06, 0x00, 0x00, 0x00, 0x1F, 0x15, 0xC4,  # RGBA color type
            0x89, 0x00, 0x00, 0x00, 0x0A, 0x49, 0x44, 0x41,  # IDAT chunk
            0x54, 0x78, 0x9C, 0x63, 0x00, 0x01, 0x00, 0x00,  # compressed data
            0x05, 0x00, 0x01, 0x0D, 0x0A, 0x2D, 0xB4, 0x00,
            0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE,  # IEND chunk
            0x42, 0x60, 0x82
        ])
        files = {"file": ("test.png", png_data, "image/png")}
        response = requests.post(f"{BASE_URL}/api/users/avatar", headers=headers, files=files)
        assert response.status_code == 200
        data = response.json()
        assert "avatar_url" in data
        assert data["avatar_url"].startswith("/api/uploads/avatars/")
        print(f"Avatar uploaded successfully: {data['avatar_url']}")


class TestVolunteerMatchingAPI:
    """Volunteer matching endpoints"""
    
    def test_volunteer_match_with_parish(self, auth_headers):
        """Test GET /api/volunteers/match?parish=kingston returns matched volunteers"""
        response = requests.get(
            f"{BASE_URL}/api/volunteers/match?parish=kingston",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "volunteers" in data
        assert "parish_filter" in data
        assert data["parish_filter"] == "kingston"
        
        print(f"Found {len(data['volunteers'])} volunteers for Kingston parish")
        
        # Verify volunteer structure if any exist
        if data["volunteers"]:
            volunteer = data["volunteers"][0]
            assert "id" in volunteer
            assert "name" in volunteer
            assert "is_verified" in volunteer
            assert "match_score" in volunteer
            print(f"First volunteer: {volunteer['name']}, verified={volunteer['is_verified']}, score={volunteer['match_score']}")
    
    def test_volunteer_match_with_request_id(self, auth_headers):
        """Test GET /api/volunteers/match?request_id=... fetches parish from request"""
        response = requests.get(
            f"{BASE_URL}/api/volunteers/match?request_id={TEST_REQUEST_ID}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "volunteers" in data
        assert "parish_filter" in data
        # The request has parish=kingston, so this should be returned
        assert data["parish_filter"] == "kingston"
        print(f"Volunteer match by request ID returned parish_filter: {data['parish_filter']}")
    
    def test_volunteer_match_default_limit(self, auth_headers):
        """Test volunteer matching respects limit parameter"""
        response = requests.get(
            f"{BASE_URL}/api/volunteers/match?limit=5",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["volunteers"]) <= 5
        print(f"Volunteer match with limit=5 returned {len(data['volunteers'])} volunteers")
    
    def test_nearby_volunteers_endpoint(self, auth_headers):
        """Test GET /api/volunteers/nearby returns volunteers sorted by distance"""
        # Test coordinates near Kingston, Jamaica
        lat, lon = 17.9714, -76.7920
        response = requests.get(
            f"{BASE_URL}/api/volunteers/nearby?latitude={lat}&longitude={lon}&radius_km=100",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "volunteers" in data
        assert "radius_km" in data
        print(f"Nearby volunteers search returned {len(data['volunteers'])} results within {data['radius_km']} km")


class TestRequestDetailsAPI:
    """Request details endpoint with parish field"""
    
    def test_request_details_returns_parish(self, auth_headers):
        """Test GET /api/requests/{id} returns parish field"""
        response = requests.get(
            f"{BASE_URL}/api/requests/{TEST_REQUEST_ID}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "id" in data
        assert "title" in data
        assert "description" in data
        assert "parish" in data
        assert "status" in data
        
        # Verify the test request has correct data
        assert data["id"] == TEST_REQUEST_ID
        assert data["parish"] == "kingston"
        
        print(f"Request details: title='{data['title']}', parish='{data['parish']}', status='{data['status']}'")
    
    def test_request_details_includes_user(self, auth_headers):
        """Test request details includes User object"""
        response = requests.get(
            f"{BASE_URL}/api/requests/{TEST_REQUEST_ID}",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "User" in data
        if data["User"]:
            assert "id" in data["User"]
            assert "name" in data["User"]
            assert "email" in data["User"]
            print(f"Request owner: {data['User']['name']} ({data['User']['email']})")


class TestProfileUpdate:
    """Profile update endpoints"""
    
    def test_update_profile_parish(self, auth_headers):
        """Test PUT /api/users/profile updates parish field"""
        # Get current profile
        response = requests.get(f"{BASE_URL}/api/users/profile", headers=auth_headers)
        original_parish = response.json().get("parish")
        
        # Update to a new parish
        new_parish = "st_andrew" if original_parish != "st_andrew" else "kingston"
        response = requests.put(
            f"{BASE_URL}/api/users/profile",
            headers=auth_headers,
            json={"parish": new_parish}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["parish"] == new_parish
        print(f"Profile updated: parish changed from '{original_parish}' to '{new_parish}'")
        
        # Restore original parish
        requests.put(
            f"{BASE_URL}/api/users/profile",
            headers=auth_headers,
            json={"parish": original_parish}
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
