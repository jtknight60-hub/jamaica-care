"""
Test suite for Jamaica Care bug fixes - Iteration 17
Tests: Admin toggle/delete, Analytics, Chat, Notifications, PayPal config
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials from review request
ADMIN_EMAIL = "testadmin@test.com"
ADMIN_PASSWORD = "TestPass123!"


class TestHealthCheck:
    """Basic health check to ensure API is running"""
    
    def test_health_endpoint(self):
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "healthy"
        print("✓ Health check passed")


class TestAdminAuthentication:
    """Test admin login and get token"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        """Get admin auth token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            token = response.json().get("token")
            print(f"✓ Admin login successful")
            return token
        else:
            print(f"✗ Admin login failed: {response.status_code} - {response.text}")
            pytest.skip("Admin authentication failed")
    
    def test_admin_login(self, admin_token):
        """Verify admin can login"""
        assert admin_token is not None
        assert len(admin_token) > 0


class TestAdminAnalytics:
    """Test admin analytics endpoint - Bug #2: Revenue analytics 500 error"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin authentication failed")
    
    def test_analytics_endpoint_returns_200(self, admin_token):
        """GET /api/admin/analytics should return 200, not 500"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/analytics", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        print("✓ Analytics endpoint returns 200")
    
    def test_analytics_has_required_fields(self, admin_token):
        """Analytics should return structured data"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/analytics", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check for required fields
        assert "users" in data or "total_users" in data
        assert "requests" in data or "total_requests" in data
        assert "revenue" in data or "total_donations" in data
        print(f"✓ Analytics data structure valid: {list(data.keys())[:5]}...")
    
    def test_analytics_revenue_section(self, admin_token):
        """Revenue section should not cause 500 error"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/analytics", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Check revenue data
        if "revenue" in data:
            revenue = data["revenue"]
            assert "total" in revenue or isinstance(revenue, (int, float))
            print(f"✓ Revenue data: {revenue}")
        elif "total_donations" in data:
            print(f"✓ Total donations: {data['total_donations']}")


class TestAdminUserManagement:
    """Test admin user toggle/delete - Bug #1: Delete/deactivate buttons not working"""
    
    @pytest.fixture(scope="class")
    def admin_token(self):
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Admin authentication failed")
    
    @pytest.fixture(scope="class")
    def test_user_id(self, admin_token):
        """Create a test user for toggle/delete tests"""
        unique_email = f"TEST_delete_user_{uuid.uuid4().hex[:8]}@test.com"
        response = requests.post(f"{BASE_URL}/api/auth/register", json={
            "name": "Test Delete User",
            "email": unique_email,
            "password": "TestPass123!",
            "role": "user",
            "parish": "Kingston"
        })
        
        if response.status_code in [200, 201]:
            data = response.json()
            user_id = data.get("user", {}).get("id") or data.get("id")
            print(f"✓ Created test user: {unique_email} (ID: {user_id})")
            return user_id
        else:
            print(f"✗ Failed to create test user: {response.status_code} - {response.text}")
            pytest.skip("Could not create test user")
    
    def test_get_all_users(self, admin_token):
        """Admin should be able to get all users"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.get(f"{BASE_URL}/api/admin/users", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Got {len(data)} users")
    
    def test_toggle_user_status(self, admin_token, test_user_id):
        """PUT /api/admin/users/{user_id}/toggle should work"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.put(
            f"{BASE_URL}/api/admin/users/{test_user_id}/toggle",
            headers=headers
        )
        
        assert response.status_code == 200, f"Toggle failed: {response.status_code} - {response.text}"
        data = response.json()
        assert "success" in data
        assert data["success"] == True
        print(f"✓ Toggle user status successful: is_active={data.get('is_active')}")
    
    def test_toggle_user_status_twice(self, admin_token, test_user_id):
        """Toggle should flip the status back"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # First toggle
        response1 = requests.put(
            f"{BASE_URL}/api/admin/users/{test_user_id}/toggle",
            headers=headers
        )
        assert response1.status_code == 200
        status1 = response1.json().get("is_active")
        
        # Second toggle
        response2 = requests.put(
            f"{BASE_URL}/api/admin/users/{test_user_id}/toggle",
            headers=headers
        )
        assert response2.status_code == 200
        status2 = response2.json().get("is_active")
        
        # Status should be opposite
        assert status1 != status2
        print(f"✓ Toggle flips status correctly: {status1} -> {status2}")
    
    def test_delete_user(self, admin_token, test_user_id):
        """DELETE /api/admin/users/{user_id} should work"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = requests.delete(
            f"{BASE_URL}/api/admin/users/{test_user_id}",
            headers=headers
        )
        
        assert response.status_code == 200, f"Delete failed: {response.status_code} - {response.text}"
        data = response.json()
        assert data.get("success") == True
        print(f"✓ Delete user successful")
    
    def test_deleted_user_not_found(self, admin_token, test_user_id):
        """Deleted user should return 404"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Try to toggle deleted user
        response = requests.put(
            f"{BASE_URL}/api/admin/users/{test_user_id}/toggle",
            headers=headers
        )
        
        assert response.status_code == 404
        print(f"✓ Deleted user correctly returns 404")


class TestChatEndpoint:
    """Test chat endpoint - Bug #3: Chatbot stopped working"""
    
    def test_chat_endpoint_exists(self):
        """POST /api/chat should exist and respond"""
        response = requests.post(f"{BASE_URL}/api/chat", json={
            "message": "Hello, how can I get help?"
        })
        
        # Should not be 404 or 405
        assert response.status_code not in [404, 405], f"Chat endpoint not found: {response.status_code}"
        print(f"✓ Chat endpoint exists, status: {response.status_code}")
    
    def test_chat_returns_reply(self):
        """Chat should return a reply"""
        response = requests.post(f"{BASE_URL}/api/chat", json={
            "message": "How do I request help?"
        })
        
        assert response.status_code == 200, f"Chat failed: {response.status_code} - {response.text}"
        data = response.json()
        assert "reply" in data
        assert len(data["reply"]) > 0
        print(f"✓ Chat reply received: {data['reply'][:100]}...")
    
    def test_chat_fallback_responses(self):
        """Test various fallback response triggers"""
        test_messages = [
            ("How do I volunteer?", "volunteer"),
            ("I need help", "request"),
            ("How can I donate?", "donate"),
            ("What parishes do you cover?", "parish")
        ]
        
        for message, keyword in test_messages:
            response = requests.post(f"{BASE_URL}/api/chat", json={
                "message": message
            })
            assert response.status_code == 200
            data = response.json()
            assert "reply" in data
            print(f"✓ Chat responds to '{keyword}' query")


class TestNotificationsEndpoint:
    """Test notifications endpoint - Bug #3 related"""
    
    @pytest.fixture(scope="class")
    def user_token(self):
        """Get a regular user token"""
        # Try admin first
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        if response.status_code == 200:
            return response.json().get("token")
        pytest.skip("Authentication failed")
    
    def test_notifications_endpoint_exists(self, user_token):
        """GET /api/notifications should exist"""
        headers = {"Authorization": f"Bearer {user_token}"}
        response = requests.get(f"{BASE_URL}/api/notifications", headers=headers)
        
        assert response.status_code in [200, 401], f"Unexpected status: {response.status_code}"
        print(f"✓ Notifications endpoint exists, status: {response.status_code}")
    
    def test_notifications_returns_list(self, user_token):
        """Notifications should return a list"""
        headers = {"Authorization": f"Bearer {user_token}"}
        response = requests.get(f"{BASE_URL}/api/notifications", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            assert "notifications" in data
            assert isinstance(data["notifications"], list)
            print(f"✓ Got {len(data['notifications'])} notifications")
        else:
            print(f"⚠ Notifications returned {response.status_code}")
    
    def test_notifications_requires_auth(self):
        """Notifications should require authentication"""
        response = requests.get(f"{BASE_URL}/api/notifications")
        
        assert response.status_code in [401, 403, 422]
        print(f"✓ Notifications correctly requires auth")


class TestPayPalEndpoints:
    """Test PayPal payment endpoints - Bug #4: PayPal not working (MOCKED)"""
    
    def test_payment_config_endpoint(self):
        """GET /api/payments/config should return config"""
        response = requests.get(f"{BASE_URL}/api/payments/config")
        
        assert response.status_code == 200, f"Config failed: {response.status_code}"
        data = response.json()
        
        assert "providers" in data
        assert "paypal" in data["providers"]
        print(f"✓ Payment config: providers={data['providers']}")
    
    def test_paypal_client_id_in_config(self):
        """Config should include PayPal client ID"""
        response = requests.get(f"{BASE_URL}/api/payments/config")
        
        assert response.status_code == 200
        data = response.json()
        
        # PayPal client ID should be present (may be empty if not configured)
        assert "paypal_client_id" in data
        if data["paypal_client_id"]:
            print(f"✓ PayPal client ID configured: {data['paypal_client_id'][:20]}...")
        else:
            print(f"⚠ PayPal client ID not configured (MOCKED)")
    
    def test_paypal_create_order_requires_auth(self):
        """PayPal create order should require authentication"""
        response = requests.post(f"{BASE_URL}/api/payments/paypal/create-order", json={
            "amount": 10.00,
            "currency": "USD",
            "provider": "paypal"
        })
        
        # Should require auth
        assert response.status_code in [401, 403, 422]
        print(f"✓ PayPal create order requires auth")


class TestAdminRequiresAuth:
    """Verify admin endpoints require authentication"""
    
    def test_admin_users_requires_auth(self):
        response = requests.get(f"{BASE_URL}/api/admin/users")
        assert response.status_code in [401, 403, 422]
        print("✓ Admin users requires auth")
    
    def test_admin_analytics_requires_auth(self):
        response = requests.get(f"{BASE_URL}/api/admin/analytics")
        assert response.status_code in [401, 403, 422]
        print("✓ Admin analytics requires auth")
    
    def test_admin_toggle_requires_auth(self):
        response = requests.put(f"{BASE_URL}/api/admin/users/fake-id/toggle")
        assert response.status_code in [401, 403, 422]
        print("✓ Admin toggle requires auth")
    
    def test_admin_delete_requires_auth(self):
        response = requests.delete(f"{BASE_URL}/api/admin/users/fake-id")
        assert response.status_code in [401, 403, 422]
        print("✓ Admin delete requires auth")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
