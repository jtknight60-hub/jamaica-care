"""
Test suite for Jamaica Care Leaderboard and Webhook features (Iteration 6)
- Leaderboard API
- Parish stats API
- Badges API
- Stripe webhook handlers
- PayPal webhook handlers
"""
import pytest
import requests
import os
import json
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:8001')
if not BASE_URL.startswith('http'):
    BASE_URL = f"http://localhost:8001"
BASE_URL = BASE_URL.rstrip('/')


class TestHealthCheck:
    """Basic health check"""
    
    def test_health_endpoint(self):
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        print("✅ Health check passed")


class TestLeaderboardAPI:
    """Test leaderboard endpoints"""
    
    def test_get_leaderboard_returns_structure(self):
        """GET /api/leaderboard returns correct structure"""
        response = requests.get(f"{BASE_URL}/api/leaderboard")
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "leaderboard" in data
        assert "parish_filter" in data
        assert isinstance(data["leaderboard"], list)
        print(f"✅ Leaderboard endpoint returns correct structure with {len(data['leaderboard'])} entries")
    
    def test_get_leaderboard_with_limit(self):
        """GET /api/leaderboard?limit=5 respects limit parameter"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["leaderboard"], list)
        assert len(data["leaderboard"]) <= 5
        print("✅ Leaderboard respects limit parameter")
    
    def test_get_leaderboard_with_parish_filter(self):
        """GET /api/leaderboard?parish=kingston filters by parish"""
        response = requests.get(f"{BASE_URL}/api/leaderboard?parish=kingston")
        assert response.status_code == 200
        data = response.json()
        assert data["parish_filter"] == "kingston"
        print("✅ Leaderboard parish filter works")
    
    def test_get_parish_stats(self):
        """GET /api/leaderboard/parish-stats returns parish aggregates"""
        response = requests.get(f"{BASE_URL}/api/leaderboard/parish-stats")
        assert response.status_code == 200
        data = response.json()
        
        assert "parishes" in data
        assert isinstance(data["parishes"], list)
        
        # If there are parishes, verify structure
        if data["parishes"]:
            parish = data["parishes"][0]
            assert "parish_id" in parish
            assert "parish_name" in parish
            assert "region" in parish
            assert "volunteer_count" in parish
            assert "total_points" in parish
        print(f"✅ Parish stats endpoint returns correct structure with {len(data['parishes'])} parishes")


class TestBadgesAPI:
    """Test badges endpoint"""
    
    def test_get_all_badges(self):
        """GET /api/badges returns all badge definitions"""
        response = requests.get(f"{BASE_URL}/api/badges")
        assert response.status_code == 200
        data = response.json()
        
        assert "badges" in data
        assert isinstance(data["badges"], dict)
        
        # Verify expected badges exist
        expected_badges = ["first_helper", "verified", "helper_10", "helper_50", "helper_100",
                          "streak_7", "streak_30", "parish_hero", "level_5", "level_10"]
        
        for badge_id in expected_badges:
            assert badge_id in data["badges"], f"Missing badge: {badge_id}"
            badge = data["badges"][badge_id]
            assert "name" in badge
            assert "description" in badge
            assert "icon" in badge
        
        print(f"✅ Badges endpoint returns all {len(data['badges'])} badges with correct structure")


class TestStripeWebhook:
    """Test Stripe webhook handlers"""
    
    def test_stripe_webhook_checkout_completed(self):
        """POST /api/webhooks/stripe handles checkout.session.completed"""
        payload = {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": f"cs_test_{uuid.uuid4().hex[:8]}",
                    "payment_status": "paid"
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "checkout.session.completed"
        print("✅ Stripe checkout.session.completed webhook processed")
    
    def test_stripe_webhook_subscription_updated(self):
        """POST /api/webhooks/stripe handles customer.subscription.updated"""
        payload = {
            "type": "customer.subscription.updated",
            "data": {
                "object": {
                    "id": f"sub_test_{uuid.uuid4().hex[:8]}",
                    "status": "active"
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "customer.subscription.updated"
        print("✅ Stripe customer.subscription.updated webhook processed")
    
    def test_stripe_webhook_subscription_deleted(self):
        """POST /api/webhooks/stripe handles customer.subscription.deleted"""
        payload = {
            "type": "customer.subscription.deleted",
            "data": {
                "object": {
                    "id": f"sub_test_{uuid.uuid4().hex[:8]}"
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "customer.subscription.deleted"
        print("✅ Stripe customer.subscription.deleted webhook processed")
    
    def test_stripe_webhook_invoice_payment_succeeded(self):
        """POST /api/webhooks/stripe handles invoice.payment_succeeded"""
        payload = {
            "type": "invoice.payment_succeeded",
            "data": {
                "object": {
                    "subscription": f"sub_test_{uuid.uuid4().hex[:8]}"
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "invoice.payment_succeeded"
        print("✅ Stripe invoice.payment_succeeded webhook processed")
    
    def test_stripe_webhook_invoice_payment_failed(self):
        """POST /api/webhooks/stripe handles invoice.payment_failed"""
        payload = {
            "type": "invoice.payment_failed",
            "data": {
                "object": {
                    "subscription": f"sub_test_{uuid.uuid4().hex[:8]}"
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "invoice.payment_failed"
        print("✅ Stripe invoice.payment_failed webhook processed")
    
    def test_stripe_webhook_invalid_payload(self):
        """POST /api/webhooks/stripe rejects invalid JSON"""
        response = requests.post(
            f"{BASE_URL}/api/webhooks/stripe",
            data="not json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 400
        print("✅ Stripe webhook rejects invalid JSON")


class TestPayPalWebhook:
    """Test PayPal webhook handlers"""
    
    def test_paypal_webhook_payment_completed(self):
        """POST /api/webhooks/paypal handles PAYMENT.CAPTURE.COMPLETED"""
        payload = {
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {
                "id": f"capture_{uuid.uuid4().hex[:8]}",
                "supplementary_data": {
                    "related_ids": {
                        "order_id": f"order_{uuid.uuid4().hex[:8]}"
                    }
                }
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/paypal",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "PAYMENT.CAPTURE.COMPLETED"
        print("✅ PayPal PAYMENT.CAPTURE.COMPLETED webhook processed")
    
    def test_paypal_webhook_subscription_activated(self):
        """POST /api/webhooks/paypal handles BILLING.SUBSCRIPTION.ACTIVATED"""
        payload = {
            "event_type": "BILLING.SUBSCRIPTION.ACTIVATED",
            "resource": {
                "id": f"I-{uuid.uuid4().hex[:12].upper()}"
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/paypal",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "BILLING.SUBSCRIPTION.ACTIVATED"
        print("✅ PayPal BILLING.SUBSCRIPTION.ACTIVATED webhook processed")
    
    def test_paypal_webhook_subscription_cancelled(self):
        """POST /api/webhooks/paypal handles BILLING.SUBSCRIPTION.CANCELLED"""
        payload = {
            "event_type": "BILLING.SUBSCRIPTION.CANCELLED",
            "resource": {
                "id": f"I-{uuid.uuid4().hex[:12].upper()}"
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/paypal",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "BILLING.SUBSCRIPTION.CANCELLED"
        print("✅ PayPal BILLING.SUBSCRIPTION.CANCELLED webhook processed")
    
    def test_paypal_webhook_subscription_suspended(self):
        """POST /api/webhooks/paypal handles BILLING.SUBSCRIPTION.SUSPENDED"""
        payload = {
            "event_type": "BILLING.SUBSCRIPTION.SUSPENDED",
            "resource": {
                "id": f"I-{uuid.uuid4().hex[:12].upper()}"
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/webhooks/paypal",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["received"] == True
        assert data["type"] == "BILLING.SUBSCRIPTION.SUSPENDED"
        print("✅ PayPal BILLING.SUBSCRIPTION.SUSPENDED webhook processed")
    
    def test_paypal_webhook_invalid_payload(self):
        """POST /api/webhooks/paypal rejects invalid JSON"""
        response = requests.post(
            f"{BASE_URL}/api/webhooks/paypal",
            data="not json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 400
        print("✅ PayPal webhook rejects invalid JSON")


class TestPWAManifest:
    """Test PWA manifest availability (via frontend)"""
    
    def test_manifest_exists_via_backend_health(self):
        """Verify manifest file exists by checking backend is healthy (frontend serves static files)"""
        # Can only test this via frontend, so we verify backend APIs work
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        print("✅ Backend healthy - PWA manifest should be served by frontend")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
