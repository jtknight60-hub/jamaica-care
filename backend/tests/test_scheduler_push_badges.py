"""
Test suite for new features:
- Weekly Reports Scheduler API
- Push Notification APIs
- Share Badge Feature (Impact Dashboard)
- E2E User Flow Testing
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "testvolunteer@test.com"
TEST_PASSWORD = "Test123!"


class TestSchedulerAPI:
    """Tests for Weekly Reports Scheduler endpoints"""
    
    def test_scheduler_status_returns_job_list(self):
        """GET /api/scheduler/status should return list of scheduled jobs"""
        response = requests.get(f"{BASE_URL}/api/scheduler/status")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "jobs" in data, "Response should contain 'jobs' key"
        assert isinstance(data["jobs"], list), "Jobs should be a list"
        assert len(data["jobs"]) > 0, "Should have at least one job"
        
        # Verify weekly_reports job exists
        job_names = [job["name"] for job in data["jobs"]]
        assert "weekly_reports" in job_names, "weekly_reports job should exist"
        
        # Verify job structure
        weekly_job = next(j for j in data["jobs"] if j["name"] == "weekly_reports")
        assert "description" in weekly_job
        assert "schedule" in weekly_job
        assert "can_trigger_manually" in weekly_job
        print(f"✓ Scheduler status returned {len(data['jobs'])} jobs")
    
    def test_weekly_reports_preview_requires_auth(self):
        """GET /api/scheduler/weekly-reports/preview should require authentication"""
        response = requests.get(f"{BASE_URL}/api/scheduler/weekly-reports/preview")
        
        # Should return 401 or 403 without auth
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Weekly reports preview requires authentication")
    
    def test_weekly_reports_preview_with_auth(self, auth_token):
        """GET /api/scheduler/weekly-reports/preview should return stats and HTML with auth"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/scheduler/weekly-reports/preview", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "user" in data, "Response should contain 'user'"
        assert "email" in data, "Response should contain 'email'"
        assert "stats" in data, "Response should contain 'stats'"
        assert "html_preview" in data, "Response should contain 'html_preview'"
        assert "week_range" in data, "Response should contain 'week_range'"
        
        # Verify stats structure
        stats = data["stats"]
        assert isinstance(stats, dict), "Stats should be a dictionary"
        
        # Verify HTML content
        assert len(data["html_preview"]) > 0, "HTML preview should not be empty"
        print(f"✓ Weekly reports preview returned for user: {data['user']}")


class TestPushNotificationAPI:
    """Tests for Push Notification endpoints"""
    
    def test_vapid_public_key_endpoint(self):
        """GET /api/push/vapid-public-key should return public key"""
        response = requests.get(f"{BASE_URL}/api/push/vapid-public-key")
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "publicKey" in data, "Response should contain 'publicKey'"
        assert len(data["publicKey"]) > 0, "Public key should not be empty"
        print(f"✓ VAPID public key returned: {data['publicKey'][:30]}...")
    
    def test_push_status_requires_auth(self):
        """GET /api/push/status should require authentication"""
        response = requests.get(f"{BASE_URL}/api/push/status")
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push status requires authentication")
    
    def test_push_status_with_auth(self, auth_token):
        """GET /api/push/status should return subscription status with auth"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/push/status", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "subscribed" in data, "Response should contain 'subscribed'"
        assert "subscription_count" in data, "Response should contain 'subscription_count'"
        assert isinstance(data["subscribed"], bool), "subscribed should be boolean"
        assert isinstance(data["subscription_count"], int), "subscription_count should be integer"
        print(f"✓ Push status: subscribed={data['subscribed']}, count={data['subscription_count']}")
    
    def test_push_subscribe_requires_auth(self):
        """POST /api/push/subscribe should require authentication"""
        response = requests.post(f"{BASE_URL}/api/push/subscribe", json={
            "subscription": {
                "endpoint": "https://test.endpoint",
                "keys": {"p256dh": "test", "auth": "test"}
            }
        })
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Push subscribe requires authentication")


class TestBadgeShareAPI:
    """Tests for Badge Card and Earned Badges endpoints"""
    
    def test_badge_card_requires_auth(self):
        """GET /api/impact/badge-card/{badge_id} should require authentication"""
        response = requests.get(f"{BASE_URL}/api/impact/badge-card/first_help")
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Badge card requires authentication")
    
    def test_badge_card_returns_data(self, auth_token):
        """GET /api/impact/badge-card/{badge_id} should return badge card data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/impact/badge-card/first_help", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "badge_id" in data, "Response should contain 'badge_id'"
        assert "badge_name" in data, "Response should contain 'badge_name'"
        assert "badge_icon" in data, "Response should contain 'badge_icon'"
        assert "badge_color" in data, "Response should contain 'badge_color'"
        assert "is_earned" in data, "Response should contain 'is_earned'"
        assert "progress" in data, "Response should contain 'progress'"
        assert "share_text" in data, "Response should contain 'share_text'"
        assert "share_urls" in data, "Response should contain 'share_urls'"
        
        # Verify progress structure
        progress = data["progress"]
        assert "current" in progress, "Progress should contain 'current'"
        assert "target" in progress, "Progress should contain 'target'"
        assert "percentage" in progress, "Progress should contain 'percentage'"
        
        # Verify share_urls structure
        share_urls = data["share_urls"]
        assert "twitter" in share_urls, "share_urls should contain 'twitter'"
        assert "facebook" in share_urls, "share_urls should contain 'facebook'"
        assert "whatsapp" in share_urls, "share_urls should contain 'whatsapp'"
        
        print(f"✓ Badge card returned: {data['badge_name']} (earned={data['is_earned']})")
    
    def test_badge_card_invalid_badge_id(self, auth_token):
        """GET /api/impact/badge-card/{badge_id} should return 404 for invalid badge"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/impact/badge-card/invalid_badge_xyz", headers=headers)
        
        assert response.status_code == 404, f"Expected 404 for invalid badge, got {response.status_code}"
        print("✓ Invalid badge ID returns 404")
    
    def test_earned_badges_requires_auth(self):
        """GET /api/impact/earned-badges should require authentication"""
        response = requests.get(f"{BASE_URL}/api/impact/earned-badges")
        
        assert response.status_code in [401, 403], f"Expected 401/403 without auth, got {response.status_code}"
        print("✓ Earned badges requires authentication")
    
    def test_earned_badges_returns_list(self, auth_token):
        """GET /api/impact/earned-badges should return badge list"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{BASE_URL}/api/impact/earned-badges", headers=headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()
        assert "earned_count" in data, "Response should contain 'earned_count'"
        assert "total_count" in data, "Response should contain 'total_count'"
        assert "earned_badges" in data, "Response should contain 'earned_badges'"
        assert "locked_badges" in data, "Response should contain 'locked_badges'"
        assert "stats" in data, "Response should contain 'stats'"
        
        assert isinstance(data["earned_badges"], list), "earned_badges should be a list"
        assert isinstance(data["locked_badges"], list), "locked_badges should be a list"
        
        # Verify badge structure if any badges exist
        all_badges = data["earned_badges"] + data["locked_badges"]
        if all_badges:
            badge = all_badges[0]
            assert "id" in badge, "Badge should have 'id'"
            assert "name" in badge, "Badge should have 'name'"
            assert "icon" in badge, "Badge should have 'icon'"
            assert "earned" in badge, "Badge should have 'earned'"
        
        print(f"✓ Earned badges: {data['earned_count']}/{data['total_count']}")
    
    def test_all_badge_ids_return_valid_cards(self, auth_token):
        """Test all badge IDs return valid badge cards"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        badge_ids = [
            "first_help", "helper_5", "helper_10", "helper_25", 
            "helper_50", "helper_100", "points_100", "points_500", "points_1000"
        ]
        
        for badge_id in badge_ids:
            response = requests.get(f"{BASE_URL}/api/impact/badge-card/{badge_id}", headers=headers)
            assert response.status_code == 200, f"Badge {badge_id} failed: {response.status_code}"
            data = response.json()
            assert data["badge_id"] == badge_id, f"Badge ID mismatch for {badge_id}"
        
        print(f"✓ All {len(badge_ids)} badge IDs return valid cards")


class TestE2EUserFlow:
    """E2E tests for volunteer journey verification"""
    
    def test_user_can_login(self):
        """User can login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        
        assert response.status_code == 200, f"Login failed: {response.status_code} - {response.text}"
        
        data = response.json()
        assert "access_token" in data or "token" in data, "Response should contain token"
        print("✓ User can login successfully")
    
    def test_user_can_access_volunteer_dashboard_data(self, auth_token):
        """User can access volunteer dashboard data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        # Test requests endpoint
        response = requests.get(f"{BASE_URL}/api/requests", headers=headers)
        assert response.status_code == 200, f"Failed to get requests: {response.status_code}"
        print("✓ User can access volunteer dashboard data (requests)")
    
    def test_user_can_view_leaderboard(self):
        """User can view leaderboard (public endpoint)"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?limit=10")
        
        assert response.status_code == 200, f"Leaderboard failed: {response.status_code}"
        
        data = response.json()
        # Leaderboard returns data in 'leaderboard' key
        assert "leaderboard" in data or "volunteers" in data or isinstance(data, list), "Should return leaderboard data"
        print("✓ User can view leaderboard")
    
    def test_user_can_access_impact_dashboard(self, auth_token):
        """User can access impact dashboard stats"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/impact/stats", headers=headers)
        assert response.status_code == 200, f"Impact stats failed: {response.status_code}"
        
        data = response.json()
        assert "user" in data, "Should contain user info"
        assert "stats" in data, "Should contain stats"
        print("✓ User can access impact dashboard")
    
    def test_user_can_view_milestones(self, auth_token):
        """User can view milestones"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/impact/milestones", headers=headers)
        assert response.status_code == 200, f"Milestones failed: {response.status_code}"
        
        data = response.json()
        assert "milestones" in data, "Should contain milestones"
        assert len(data["milestones"]) > 0, "Should have milestones"
        print("✓ User can view milestones")
    
    def test_user_profile_endpoint(self, auth_token):
        """User can access their profile"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/users/me", headers=headers)
        assert response.status_code == 200, f"Profile failed: {response.status_code}"
        
        data = response.json()
        assert "email" in data, "Should contain email"
        print(f"✓ User profile accessible: {data.get('email', 'N/A')}")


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
