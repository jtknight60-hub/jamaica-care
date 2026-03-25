"""
Test suite for Jamaica Care authentication and social login functionality.
Tests cover:
- Regular email/password login
- Admin login and dashboard access
- Registration with role restrictions (no admin registration)
- Google OAuth callback endpoint
- Token verification
"""

import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthCheck:
    """Basic health check tests"""
    
    def test_health_endpoint(self):
        """Test that the health endpoint is accessible"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "ok"
        print("✓ Health check passed")


class TestRegularLogin:
    """Tests for regular email/password login"""
    
    def test_admin_login_success(self):
        """Test admin login with valid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": "jamaicacare8@gmail.com",
                "password": "B0?dm3iJ@m@!CaE"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "token" in data
        assert "user" in data
        assert data["user"]["role"] == "admin"
        assert data["user"]["email"] == "jamaicacare8@gmail.com"
        print(f"✓ Admin login successful, role: {data['user']['role']}")
        
        return data["token"]
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": "invalid@test.com",
                "password": "wrongpassword"
            }
        )
        assert response.status_code in [401, 404]
        print("✓ Invalid credentials correctly rejected")
    
    def test_login_missing_fields(self):
        """Test login with missing fields"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test@test.com"}
        )
        assert response.status_code == 422  # Validation error
        print("✓ Missing fields correctly rejected")


class TestRegistration:
    """Tests for user registration"""
    
    def test_register_user_success(self):
        """Test successful user registration"""
        unique_email = f"test_user_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "name": "Test User",
                "email": unique_email,
                "password": "testpass123",
                "role": "user"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "token" in data
        assert "user" in data
        assert data["user"]["role"] == "user"
        assert data["user"]["email"] == unique_email
        print(f"✓ User registration successful: {unique_email}")
    
    def test_register_volunteer_success(self):
        """Test successful volunteer registration"""
        unique_email = f"test_volunteer_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "name": "Test Volunteer",
                "email": unique_email,
                "password": "testpass123",
                "role": "volunteer"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data["user"]["role"] == "volunteer"
        print(f"✓ Volunteer registration successful: {unique_email}")
    
    def test_register_admin_blocked(self):
        """Test that admin registration is blocked - should default to 'user' role"""
        unique_email = f"test_admin_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "name": "Test Admin Attempt",
                "email": unique_email,
                "password": "testpass123",
                "role": "admin"  # Attempting to register as admin
            }
        )
        
        # Registration should succeed but role should be 'user' not 'admin'
        assert response.status_code == 200
        data = response.json()
        
        # The backend should reject admin role and default to 'user'
        assert data["user"]["role"] == "user", f"Expected 'user' role but got '{data['user']['role']}'"
        print(f"✓ Admin registration correctly blocked - user created with 'user' role instead")
    
    def test_register_duplicate_email(self):
        """Test registration with duplicate email"""
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "name": "Duplicate User",
                "email": "jamaicacare8@gmail.com",  # Existing admin email
                "password": "testpass123",
                "role": "user"
            }
        )
        assert response.status_code == 409  # Conflict
        print("✓ Duplicate email correctly rejected")


class TestGoogleOAuthCallback:
    """Tests for Google OAuth callback endpoint"""
    
    def test_google_callback_invalid_session(self):
        """Test Google callback with invalid session_id"""
        response = requests.post(
            f"{BASE_URL}/api/auth/google/callback",
            json={"session_id": "invalid_session_123"}
        )
        
        # Should return error for invalid session
        assert response.status_code in [401, 500]
        data = response.json()
        assert "detail" in data
        print(f"✓ Invalid session correctly rejected: {data.get('detail', 'No detail')}")
    
    def test_google_callback_missing_session_id(self):
        """Test Google callback without session_id"""
        response = requests.post(
            f"{BASE_URL}/api/auth/google/callback",
            json={}
        )
        
        # Should return validation error
        assert response.status_code == 422
        print("✓ Missing session_id correctly rejected")


class TestTokenVerification:
    """Tests for token verification"""
    
    def test_verify_valid_token(self):
        """Test token verification with valid token"""
        # First login to get a token
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": "jamaicacare8@gmail.com",
                "password": "B0?dm3iJ@m@!CaE"
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["token"]
        
        # Verify the token
        verify_response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert verify_response.status_code == 200
        data = verify_response.json()
        
        assert data.get("status") == "ok"
        assert "user" in data
        print(f"✓ Token verification successful for user: {data['user']['email']}")
    
    def test_verify_invalid_token(self):
        """Test token verification with invalid token"""
        response = requests.get(
            f"{BASE_URL}/api/auth/verify",
            headers={"Authorization": "Bearer invalid_token_123"}
        )
        assert response.status_code == 401
        print("✓ Invalid token correctly rejected")
    
    def test_verify_missing_token(self):
        """Test token verification without token"""
        response = requests.get(f"{BASE_URL}/api/auth/verify")
        assert response.status_code == 401
        print("✓ Missing token correctly rejected")


class TestAdminDashboard:
    """Tests for admin dashboard access"""
    
    def test_admin_users_endpoint(self):
        """Test admin can access users list"""
        # Login as admin
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": "jamaicacare8@gmail.com",
                "password": "B0?dm3iJ@m@!CaE"
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["token"]
        
        # Access admin users endpoint
        response = requests.get(
            f"{BASE_URL}/api/admin/users",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) > 0
        print(f"✓ Admin users endpoint accessible, found {len(data)} users")
    
    def test_admin_requests_endpoint(self):
        """Test admin can access requests list"""
        # Login as admin
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={
                "email": "jamaicacare8@gmail.com",
                "password": "B0?dm3iJ@m@!CaE"
            }
        )
        token = login_response.json()["token"]
        
        # Access admin requests endpoint
        response = requests.get(
            f"{BASE_URL}/api/admin/requests",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        print("✓ Admin requests endpoint accessible")
    
    def test_non_admin_cannot_access_admin_endpoints(self):
        """Test that non-admin users cannot access admin endpoints"""
        # Register a regular user
        unique_email = f"test_nonadmin_{uuid.uuid4().hex[:8]}@test.com"
        register_response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "name": "TEST_Non Admin User",
                "email": unique_email,
                "password": "testpass123",
                "role": "user"
            }
        )
        assert register_response.status_code == 200
        token = register_response.json()["token"]
        
        # Try to access admin endpoint
        response = requests.get(
            f"{BASE_URL}/api/admin/users",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 403  # Forbidden
        print("✓ Non-admin correctly blocked from admin endpoints")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
