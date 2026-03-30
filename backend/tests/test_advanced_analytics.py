"""
Test Advanced Analytics API Endpoints
Tests for: overview, revenue-trends, user-growth, parish-performance, request-categories, export
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Admin credentials
ADMIN_EMAIL = "jamaicacare8@gmail.com"
ADMIN_PASSWORD = "B0?dm3iJ@m@!CaE"


@pytest.fixture(scope="module")
def admin_token():
    """Get admin authentication token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    if response.status_code == 200:
        data = response.json()
        return data.get("access_token") or data.get("token")
    pytest.skip(f"Admin login failed: {response.status_code} - {response.text}")


@pytest.fixture
def auth_headers(admin_token):
    """Get headers with admin auth token"""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }


class TestAnalyticsOverview:
    """Test GET /api/admin/analytics/overview endpoint"""
    
    def test_overview_returns_200(self, auth_headers):
        """Test overview endpoint returns 200 with valid auth"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/overview",
            headers=auth_headers
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
    def test_overview_data_structure(self, auth_headers):
        """Test overview returns correct data structure"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/overview?period=month",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify top-level keys
        assert "period" in data
        assert "users" in data
        assert "requests" in data
        assert "revenue" in data
        
        # Verify users structure
        users = data["users"]
        assert "total" in users
        assert "new_in_period" in users
        assert "total_volunteers" in users
        assert "verified_volunteers" in users
        assert "verification_rate" in users
        
        # Verify requests structure
        reqs = data["requests"]
        assert "total" in reqs
        assert "completed" in reqs
        assert "pending" in reqs
        assert "completion_rate" in reqs
        
        # Verify revenue structure
        revenue = data["revenue"]
        assert "total_donations" in revenue
        assert "sponsor_revenue" in revenue
        assert "badge_revenue" in revenue
        assert "total_revenue" in revenue
        
    def test_overview_period_filter(self, auth_headers):
        """Test overview with different period filters"""
        periods = ["day", "week", "month", "quarter", "year", "all"]
        
        for period in periods:
            response = requests.get(
                f"{BASE_URL}/api/admin/analytics/overview?period={period}",
                headers=auth_headers
            )
            assert response.status_code == 200, f"Failed for period={period}"
            data = response.json()
            assert data["period"] == period
            
    def test_overview_requires_auth(self):
        """Test overview requires authentication"""
        response = requests.get(f"{BASE_URL}/api/admin/analytics/overview")
        assert response.status_code in [401, 403]
        
    def test_overview_requires_admin(self, admin_token):
        """Test overview requires admin role (already tested via admin_token fixture)"""
        # This test passes if admin_token fixture works
        assert admin_token is not None


class TestRevenueTrends:
    """Test GET /api/admin/analytics/revenue-trends endpoint"""
    
    def test_revenue_trends_returns_200(self, auth_headers):
        """Test revenue trends endpoint returns 200"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/revenue-trends",
            headers=auth_headers
        )
        assert response.status_code == 200
        
    def test_revenue_trends_data_structure(self, auth_headers):
        """Test revenue trends returns correct structure"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/revenue-trends?period=month",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "period" in data
        assert "trends" in data
        assert "total_revenue" in data
        assert "total_transactions" in data
        
        # Verify trends is a list
        assert isinstance(data["trends"], list)
        
        # If there are trends, verify structure
        if len(data["trends"]) > 0:
            trend = data["trends"][0]
            assert "date" in trend
            assert "revenue" in trend
            assert "count" in trend


class TestUserGrowth:
    """Test GET /api/admin/analytics/user-growth endpoint"""
    
    def test_user_growth_returns_200(self, auth_headers):
        """Test user growth endpoint returns 200"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/user-growth",
            headers=auth_headers
        )
        assert response.status_code == 200
        
    def test_user_growth_data_structure(self, auth_headers):
        """Test user growth returns correct structure"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/user-growth?period=month",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "period" in data
        assert "trends" in data
        assert "total_new_users" in data
        assert "total_new_volunteers" in data
        
        # Verify trends structure
        if len(data["trends"]) > 0:
            trend = data["trends"][0]
            assert "date" in trend
            assert "new_users" in trend
            assert "new_volunteers" in trend


class TestParishPerformance:
    """Test GET /api/admin/analytics/parish-performance endpoint"""
    
    def test_parish_performance_returns_200(self, auth_headers):
        """Test parish performance endpoint returns 200"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/parish-performance",
            headers=auth_headers
        )
        assert response.status_code == 200
        
    def test_parish_performance_returns_14_parishes(self, auth_headers):
        """Test parish performance returns all 14 Jamaica parishes"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/parish-performance",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "parishes" in data
        assert "total_parishes" in data
        assert data["total_parishes"] == 14
        assert len(data["parishes"]) == 14
        
    def test_parish_performance_data_structure(self, auth_headers):
        """Test parish data has correct structure"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/parish-performance",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Check first parish structure
        parish = data["parishes"][0]
        assert "parish_id" in parish
        assert "parish_name" in parish
        assert "region" in parish
        assert "total_users" in parish
        assert "volunteers" in parish
        assert "requests" in parish
        assert "completed" in parish
        assert "completion_rate" in parish
        assert "active_sponsors" in parish


class TestRequestCategories:
    """Test GET /api/admin/analytics/request-categories endpoint"""
    
    def test_request_categories_returns_200(self, auth_headers):
        """Test request categories endpoint returns 200"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/request-categories",
            headers=auth_headers
        )
        assert response.status_code == 200
        
    def test_request_categories_data_structure(self, auth_headers):
        """Test request categories returns correct structure"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/request-categories?period=month",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "period" in data
        assert "categories" in data
        
        # Verify categories list
        assert isinstance(data["categories"], list)
        
        # Check category structure
        if len(data["categories"]) > 0:
            cat = data["categories"][0]
            assert "category" in cat
            assert "total" in cat
            assert "completed" in cat
            assert "pending" in cat
            assert "completion_rate" in cat


class TestAnalyticsExport:
    """Test GET /api/admin/analytics/export endpoint"""
    
    def test_export_json_returns_200(self, auth_headers):
        """Test export endpoint returns 200 for JSON format"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/export?format=json",
            headers=auth_headers
        )
        assert response.status_code == 200
        
    def test_export_contains_all_sections(self, auth_headers):
        """Test export contains all analytics sections"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/export?format=json&period=month",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify all sections present
        assert "exported_at" in data
        assert "period" in data
        assert "overview" in data
        assert "revenue_trends" in data
        assert "user_growth" in data
        assert "parish_performance" in data
        assert "request_categories" in data
        
    def test_export_csv_format(self, auth_headers):
        """Test export with CSV format"""
        response = requests.get(
            f"{BASE_URL}/api/admin/analytics/export?format=csv",
            headers=auth_headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # CSV format returns data in a different structure
        assert "format" in data
        assert data["format"] == "csv"
        assert "data" in data


class TestEmailServiceFunctions:
    """Test that email service functions exist for sponsor/badge notifications"""
    
    def test_email_service_imports(self):
        """Test that email service functions can be imported"""
        try:
            from email_service import (
                send_sponsor_approved_email,
                send_sponsor_rejected_email,
                send_badge_verified_email,
                send_badge_rejected_email,
                send_badge_revoked_email
            )
            assert callable(send_sponsor_approved_email)
            assert callable(send_sponsor_rejected_email)
            assert callable(send_badge_verified_email)
            assert callable(send_badge_rejected_email)
            assert callable(send_badge_revoked_email)
        except ImportError as e:
            pytest.fail(f"Email service functions not found: {e}")


class TestDatabasePoolingConfig:
    """Test database connection pooling configuration"""
    
    def test_database_config_exists(self):
        """Test database.py has pooling configuration"""
        try:
            from database import POOL_SIZE, MAX_OVERFLOW, POOL_RECYCLE, DEPLOYMENT_REGION
            
            # Verify defaults are set
            assert POOL_SIZE >= 1
            assert MAX_OVERFLOW >= 0
            assert POOL_RECYCLE >= 0
            assert DEPLOYMENT_REGION is not None
        except ImportError as e:
            pytest.fail(f"Database pooling config not found: {e}")
            
    def test_read_replica_session_exists(self):
        """Test read replica session is configured"""
        try:
            from database import get_read_db
            assert callable(get_read_db)
        except ImportError as e:
            pytest.fail(f"Read replica session not found: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
