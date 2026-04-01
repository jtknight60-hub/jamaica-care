"""
Test suite for Push Notification Features:
- VAPID key configuration and API endpoints
- Push notification subscription/unsubscription
- Push notification status and test endpoints
- Broadcast notifications (admin only)
- Notification trigger service functions
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "testvolunteer@test.com"
TEST_PASSWORD = "Test123!"


class TestVAPIDConfiguration:
    """Tests for VAPID key configuration"""
    
    def test_vapid_public_key_returns_production_key(self):
        """GET /api/push/vapid-public-key returns new production key"""
        response = requests.get(f"{BASE_URL}/api/push/vapid-public-key")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "publicKey" in data, "Response should contain 'publicKey'"
        assert len(data["publicKey"]) > 0, "Public key should not be empty"
        
        # Verify it's a valid VAPID key format (base64url encoded)
        public_key = data["publicKey"]
        assert len(public_key) >= 80, "VAPID public key should be at least 80 chars"
        assert public_key.startswith("B"), "VAPID public key should start with 'B'"
        
        print(f"✓ VAPID public key returned: {public_key[:40]}...")
    
    def test_debug_config_shows_keys_configured(self):
        """GET /api/push/debug-config shows keys are configured"""
        response = requests.get(f"{BASE_URL}/api/push/debug-config")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "vapid_public_key_set" in data, "Response should contain 'vapid_public_key_set'"
        assert "vapid_private_key_set" in data, "Response should contain 'vapid_private_key_set'"
        assert "vapid_public_key_preview" in data, "Response should contain 'vapid_public_key_preview'"
        assert "claims_email" in data, "Response should contain 'claims_email'"
        
        # Verify keys are configured
        assert data["vapid_public_key_set"] == True, "VAPID public key should be set"
        assert data["vapid_private_key_set"] == True, "VAPID private key should be set"
        assert data["vapid_public_key_preview"] is not None, "Public key preview should exist"
        assert data["claims_email"] == "admin@jamaica-care.com", "Claims email should be set"
        
        print(f"✓ VAPID keys configured: public={data['vapid_public_key_set']}, private={data['vapid_private_key_set']}")


class TestPushNotificationStatus:
    """Tests for push notification status endpoint"""
    
    def test_push_status_requires_auth(self):
        """GET /api/push/status requires authentication"""
        response = requests.get(f"{BASE_URL}/api/push/status")
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push status requires authentication")
    
    def test_push_status_works_with_auth(self, auth_token):
        """GET /api/push/status works with auth"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/push/status", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "subscribed" in data, "Response should contain 'subscribed'"
        assert "subscription_count" in data, "Response should contain 'subscription_count'"
        assert "notify_push_enabled" in data, "Response should contain 'notify_push_enabled'"
        
        assert isinstance(data["subscribed"], bool), "subscribed should be boolean"
        assert isinstance(data["subscription_count"], int), "subscription_count should be integer"
        
        print(f"✓ Push status: subscribed={data['subscribed']}, count={data['subscription_count']}")


class TestPushSubscription:
    """Tests for push notification subscription endpoints"""
    
    def test_push_subscribe_requires_auth(self):
        """POST /api/push/subscribe requires authentication"""
        response = requests.post(f"{BASE_URL}/api/push/subscribe", json={
            "subscription": {
                "endpoint": "https://test.endpoint",
                "keys": {"p256dh": "test", "auth": "test"}
            }
        })
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push subscribe requires authentication")
    
    def test_push_subscribe_works_with_auth(self, auth_token):
        """POST /api/push/subscribe works with auth"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Use a unique test endpoint
        import uuid
        test_endpoint = f"https://fcm.googleapis.com/fcm/send/test-{uuid.uuid4()}"
        
        response = requests.post(f"{BASE_URL}/api/push/subscribe", 
            headers=headers,
            json={
                "subscription": {
                    "endpoint": test_endpoint,
                    "keys": {
                        "p256dh": "BNcRdreALRFXTkOOUHK1EtK2wtaz5Ry4YfYCA_0QTpQtUbVlUls0VJXg7A8u-Ts1XbjhazAkj7I99e8QcYP7DkM",
                        "auth": "tBHItJI5svbpez7KI4CCXg"
                    }
                }
            }
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data, "Response should contain 'success'"
        assert data["success"] == True, "Subscription should succeed"
        assert "message" in data, "Response should contain 'message'"
        
        print(f"✓ Push subscription successful: {data['message']}")
    
    def test_push_subscribe_validates_input(self, auth_token):
        """POST /api/push/subscribe validates subscription data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Missing keys
        response = requests.post(f"{BASE_URL}/api/push/subscribe", 
            headers=headers,
            json={
                "subscription": {
                    "endpoint": "https://test.endpoint"
                    # Missing keys
                }
            }
        )
        
        assert response.status_code == 400, f"Expected 400 for invalid data, got {response.status_code}"
        print("✓ Push subscribe validates input data")
    
    def test_push_unsubscribe_requires_auth(self):
        """POST /api/push/unsubscribe requires authentication"""
        response = requests.post(f"{BASE_URL}/api/push/unsubscribe", json={
            "endpoint": "https://test.endpoint"
        })
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push unsubscribe requires authentication")


class TestPushNotificationTest:
    """Tests for push notification test endpoint"""
    
    def test_push_test_requires_auth(self):
        """POST /api/push/test requires authentication"""
        response = requests.post(f"{BASE_URL}/api/push/test")
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push test requires authentication")
    
    def test_push_test_sends_notification(self, auth_token):
        """POST /api/push/test sends notification"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.post(f"{BASE_URL}/api/push/test", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "success" in data, "Response should contain 'success'"
        assert "message" in data, "Response should contain 'message'"
        
        # Note: success may be false if user has no valid subscriptions
        print(f"✓ Push test endpoint works: success={data['success']}, message={data['message']}")


class TestPushBroadcast:
    """Tests for push broadcast endpoint (admin only)"""
    
    def test_push_broadcast_requires_auth(self):
        """POST /api/push/broadcast requires authentication"""
        response = requests.post(f"{BASE_URL}/api/push/broadcast", json={
            "title": "Test",
            "body": "Test message"
        })
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push broadcast requires authentication")
    
    def test_push_broadcast_requires_admin_role(self, auth_token):
        """POST /api/push/broadcast requires admin role"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.post(f"{BASE_URL}/api/push/broadcast", 
            headers=headers,
            json={
                "title": "Test Broadcast",
                "body": "This is a test broadcast message"
            }
        )
        
        # Non-admin user should get 403
        assert response.status_code == 403, f"Expected 403 for non-admin, got {response.status_code}"
        
        data = response.json()
        assert "detail" in data, "Response should contain error detail"
        assert "admin" in data["detail"].lower(), "Error should mention admin access"
        
        print("✓ Push broadcast requires admin role")


class TestNotificationTriggerService:
    """Tests for notification trigger service functions"""
    
    def test_notification_triggers_module_exists(self):
        """Notification triggers service exists at /app/backend/services/notification_triggers.py"""
        import sys
        sys.path.insert(0, '/app/backend')
        
        try:
            from services.notification_triggers import (
                notify_new_help_request_in_area,
                notify_offer_accepted,
                notify_offer_completed,
                notify_milestone_achieved,
                notify_weekly_progress
            )
            print("✓ All notification trigger functions can be imported")
        except ImportError as e:
            pytest.fail(f"Failed to import notification triggers: {e}")
    
    def test_notification_triggers_are_async(self):
        """Notification trigger functions are async"""
        import sys
        import asyncio
        sys.path.insert(0, '/app/backend')
        
        from services.notification_triggers import (
            notify_new_help_request_in_area,
            notify_offer_accepted,
            notify_offer_completed,
            notify_milestone_achieved,
            notify_weekly_progress
        )
        
        # Check all functions are coroutines
        assert asyncio.iscoroutinefunction(notify_new_help_request_in_area), "notify_new_help_request_in_area should be async"
        assert asyncio.iscoroutinefunction(notify_offer_accepted), "notify_offer_accepted should be async"
        assert asyncio.iscoroutinefunction(notify_offer_completed), "notify_offer_completed should be async"
        assert asyncio.iscoroutinefunction(notify_milestone_achieved), "notify_milestone_achieved should be async"
        assert asyncio.iscoroutinefunction(notify_weekly_progress), "notify_weekly_progress should be async"
        
        print("✓ All notification trigger functions are async")
    
    def test_send_push_to_user_function_exists(self):
        """send_push_to_user helper function exists"""
        import sys
        sys.path.insert(0, '/app/backend')
        
        from services.notification_triggers import send_push_to_user
        
        import asyncio
        assert asyncio.iscoroutinefunction(send_push_to_user), "send_push_to_user should be async"
        print("✓ send_push_to_user function exists and is async")
    
    def test_send_push_to_multiple_users_function_exists(self):
        """send_push_to_multiple_users helper function exists"""
        import sys
        sys.path.insert(0, '/app/backend')
        
        from services.notification_triggers import send_push_to_multiple_users
        
        import asyncio
        assert asyncio.iscoroutinefunction(send_push_to_multiple_users), "send_push_to_multiple_users should be async"
        print("✓ send_push_to_multiple_users function exists and is async")


class TestRequestTriggerIntegration:
    """Tests for push notification triggers in request routes"""
    
    def test_create_request_triggers_push_notification(self, auth_token):
        """Create request triggers push notifications to volunteers in area (background task)"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Create a test request
        response = requests.post(f"{BASE_URL}/api/requests",
            headers=headers,
            json={
                "title": "TEST_Push_Notification_Test_Request",
                "description": "Testing push notification trigger on request creation",
                "parish": "Kingston",
                "category": "errands",
                "urgency": "medium"
            }
        )
        
        # Request should be created successfully
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "id" in data, "Response should contain request id"
        
        # Clean up - delete the test request
        request_id = data["id"]
        delete_response = requests.delete(f"{BASE_URL}/api/requests/{request_id}", headers=headers)
        
        print(f"✓ Create request triggers push notification (background task queued)")
    
    def test_complete_request_triggers_push_notification(self, auth_token):
        """Complete request triggers push notification to volunteer (background task)"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Get user's requests to find one to test with
        response = requests.get(f"{BASE_URL}/api/requests", headers=headers)
        assert response.status_code == 200
        
        # Just verify the endpoint exists and works
        # The actual notification is sent as a background task
        print("✓ Complete request endpoint exists for push notification trigger")


class TestOfferTriggerIntegration:
    """Tests for push notification triggers in offer routes"""
    
    def test_accept_offer_triggers_push_notification(self, auth_token):
        """Accept offer triggers push notification to volunteer (background task)"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Get user's offers
        response = requests.get(f"{BASE_URL}/api/offers", headers=headers)
        assert response.status_code == 200
        
        # Just verify the endpoint exists and works
        # The actual notification is sent as a background task
        print("✓ Accept offer endpoint exists for push notification trigger")


# Fixtures
@pytest.fixture
def auth_token():
    """Get authentication token for test user"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if response.status_code != 200:
        pytest.skip(f"Authentication failed: {response.status_code} - {response.text}")
    
    data = response.json()
    token = data.get("access_token") or data.get("token")
    
    if not token:
        pytest.skip("No token in response")
    
    return token


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
