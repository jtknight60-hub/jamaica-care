#!/usr/bin/env python3
"""
Jamaica Care Backend API Testing Suite
Tests all critical APIs including auth, social login, email service, and map data
"""

import requests
import json
import sys
import time
from datetime import datetime
from typing import Dict, Any, Optional

class JamaicaCareTester:
    def __init__(self, base_url="https://work-continuity-10.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_result(self, test_name, passed, details=""):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
        
        result = {
            "test": test_name,
            "status": "PASSED" if passed else "FAILED",
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        print(f"{status} - {test_name}")
        if details:
            print(f"   Details: {details}")
        return passed

    def run_api_test(self, name, method, endpoint, expected_status=200, data=None, require_auth=True):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if require_auth and self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        elif require_auth and not self.token:
            return self.log_result(name, False, "No auth token available")

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                return self.log_result(name, False, f"Unsupported method: {method}")

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f" (Expected {expected_status})"
                try:
                    error_detail = response.json()
                    if 'detail' in error_detail:
                        details += f", Error: {error_detail['detail']}"
                except:
                    details += f", Response: {response.text[:200]}"
            else:
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(response_data) > 0:
                        key_count = len(response_data.keys())
                        details += f", Keys: {key_count}"
                        if 'plans' in response_data:
                            details += f", Plans: {len(response_data['plans'])}"
                except:
                    pass

            return self.log_result(name, success, details), response.json() if success else {}

        except requests.exceptions.Timeout:
            return self.log_result(name, False, "Request timeout"), {}
        except requests.exceptions.ConnectionError:
            return self.log_result(name, False, "Connection error"), {}
        except Exception as e:
            return self.log_result(name, False, f"Error: {str(e)}"), {}

    def setup_test_user(self):
        """Create and login a test user"""
        print("\n🔧 Setting up test user...")
        
        # Create test user
        test_email = f"paytest_{datetime.now().strftime('%H%M%S')}@test.com"
        test_password = "TestPass123!"
        
        register_data = {
            "name": "Payment Test User",
            "email": test_email,
            "password": test_password,
            "role": "user"
        }
        
        success, response = self.run_api_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            register_data,
            require_auth=False
        )
        
        if success and 'token' in response:
            self.token = response['token']
            self.user_id = response['user']['id']
            print(f"   User created with ID: {self.user_id}")
            return True
        
        # If registration fails, try login with existing user
        login_data = {
            "email": "test@example.com",
            "password": "password123"
        }
        
        success, response = self.run_api_test(
            "User Login Fallback",
            "POST", 
            "auth/login",
            200,
            login_data,
            require_auth=False
        )
        
        if success and 'token' in response:
            self.token = response['token']
            self.user_id = response['user']['id']
            return True
            
        return False

    def test_payment_plans(self):
        """Test GET /api/payments/plans"""
        print("\n💰 Testing Payment Plans...")
        
        success, response = self.run_api_test(
            "Get Payment Plans",
            "GET",
            "api/payments/plans",
            200,
            require_auth=False
        )
        
        if success:
            # Verify response structure
            required_keys = ['plans', 'transaction_fee_percent', 'providers']
            has_all_keys = all(key in response for key in required_keys)
            
            if has_all_keys:
                plans = response['plans']
                expected_plans = ['premium_monthly', 'premium_yearly', 'featured_request', 'donation_small', 'donation_medium', 'donation_large']
                has_expected_plans = all(plan in plans for plan in expected_plans)
                
                self.log_result("Payment Plans Structure", has_expected_plans, 
                              f"Plans: {list(plans.keys())}, Fee: {response['transaction_fee_percent']}%")
            else:
                self.log_result("Payment Plans Structure", False, f"Missing keys: {set(required_keys) - set(response.keys())}")
        
        return success

    def test_stripe_integration(self):
        """Test Stripe payment endpoints"""
        print("\n💳 Testing Stripe Integration...")
        
        if not self.token:
            self.log_result("Stripe Checkout", False, "No auth token")
            return False
            
        # Test Stripe checkout
        checkout_data = {
            "plan_id": "premium_monthly",
            "provider": "stripe",
            "origin_url": "http://localhost:3000"
        }
        
        success, response = self.run_api_test(
            "Stripe Checkout Creation",
            "POST",
            "api/payments/stripe/checkout",
            200,
            checkout_data
        )
        
        if success and 'session_id' in response:
            session_id = response['session_id']
            
            # Test status check
            self.run_api_test(
                "Stripe Payment Status",
                "GET",
                f"api/payments/stripe/status/{session_id}",
                200,
                require_auth=False
            )
        
        return success

    def test_paypal_integration(self):
        """Test PayPal payment endpoints"""
        print("\n🅿️ Testing PayPal Integration...")
        
        if not self.token:
            self.log_result("PayPal Order", False, "No auth token")
            return False
            
        # Test PayPal order creation
        order_data = {
            "plan_id": "premium_monthly",
            "provider": "paypal",
            "origin_url": "http://localhost:3000"
        }
        
        success, response = self.run_api_test(
            "PayPal Order Creation",
            "POST",
            "api/payments/paypal/create-order",
            200,
            order_data
        )
        
        # Note: We can't easily test capture without going through PayPal's approval flow
        return success

    def test_donations(self):
        """Test donation endpoints"""
        print("\n💝 Testing Donations...")
        
        # Test Stripe donation (no auth required)
        stripe_donation = {
            "amount": 25.0,
            "donor_name": "Test Donor",
            "donor_email": "donor@test.com",
            "message": "Test donation via Stripe",
            "is_anonymous": False,
            "provider": "stripe",
            "origin_url": "http://localhost:3000"
        }
        
        success1, _ = self.run_api_test(
            "Stripe Donation",
            "POST",
            "api/payments/donate",
            200,
            stripe_donation,
            require_auth=False
        )
        
        # Test PayPal donation (no auth required)
        paypal_donation = {
            "amount": 50.0,
            "donor_name": "Anonymous",
            "message": "Test donation via PayPal",
            "is_anonymous": True,
            "provider": "paypal",
            "origin_url": "http://localhost:3000"
        }
        
        success2, _ = self.run_api_test(
            "PayPal Donation",
            "POST",
            "api/payments/donate",
            200,
            paypal_donation,
            require_auth=False
        )
        
        return success1 and success2

    def test_user_payments(self):
        """Test user-specific payment endpoints"""
        print("\n👤 Testing User Payment Data...")
        
        if not self.token:
            self.log_result("User Subscriptions", False, "No auth token")
            self.log_result("User Transactions", False, "No auth token")
            return False
        
        # Test get user subscriptions
        success1, _ = self.run_api_test(
            "Get User Subscriptions",
            "GET",
            "api/subscriptions/my",
            200
        )
        
        # Test get user transactions
        success2, _ = self.run_api_test(
            "Get User Transactions",
            "GET",
            "api/payments/transactions",
            200
        )
        
        return success1 and success2

    def test_featured_request_payment(self):
        """Test feature request payment"""
        print("\n⭐ Testing Featured Request Payment...")
        
        if not self.token:
            self.log_result("Featured Request Payment", False, "No auth token")
            return False
            
        # First create a test request
        request_data = {
            "title": "Test Request for Featuring",
            "description": "This is a test request to be featured",
            "budget": 100.0
        }
        
        success, response = self.run_api_test(
            "Create Test Request",
            "POST",
            "api/requests",
            200,
            request_data
        )
        
        if success and 'id' in response:
            request_id = response['id']
            
            # Test feature payment
            feature_data = {
                "request_id": request_id,
                "provider": "stripe",
                "origin_url": "http://localhost:3000"
            }
            
            return self.run_api_test(
                "Feature Request Payment",
                "POST",
                "api/payments/feature-request",
                200,
                feature_data
            )[0]
        
        return False

        
    def test_google_oauth_callback(self):
        """Test Google OAuth callback endpoint"""
        print("\n🔐 Testing Google OAuth Callback...")
        
        # Test with valid session_id structure
        callback_data = {
            "session_id": "test_session_12345_google_auth"
        }
        
        # This should fail with 401 since it's a test session_id, but endpoint should exist
        success, response = self.run_api_test(
            "Google OAuth Callback",
            "POST",
            "api/auth/google/callback",
            401,  # Expecting 401 for invalid session
            callback_data,
            require_auth=False
        )
        
        # Test with missing session_id
        success2, _ = self.run_api_test(
            "Google OAuth Callback (Missing Data)",
            "POST",
            "api/auth/google/callback", 
            422,  # Expecting validation error
            {},
            require_auth=False
        )
        
        return success and success2

    def test_chat_api(self):
        """Test chat functionality"""
        print("\n💬 Testing Chat API...")
        
        chat_data = {
            "message": "Hello, I need help with accessibility services in Jamaica",
            "session_id": "test_chat_session_123"
        }
        
        success, response = self.run_api_test(
            "Chat API",
            "POST",
            "api/chat",
            200,
            chat_data,
            require_auth=False
        )
        
        if success:
            # Verify response structure
            required_keys = ['reply', 'session_id']
            has_all_keys = all(key in response for key in required_keys)
            self.log_result("Chat Response Structure", has_all_keys, 
                          f"Keys: {list(response.keys()) if response else 'None'}")
            
            # Verify reply content
            if 'reply' in response and response['reply']:
                reply_length = len(response['reply'])
                self.log_result("Chat Reply Content", reply_length > 10, 
                              f"Reply length: {reply_length} chars")
        
        return success
    def test_contact_form(self):
        """Test contact form submission"""
        print("\n📝 Testing Contact Form...")
        
        contact_data = {
            "name": "Test User",
            "email": "test@example.com",
            "subject": "Testing Contact Form",
            "message": "This is a test message from the automated testing system."
        }
        
        success, response = self.run_api_test(
            "Contact Form Submission",
            "POST",
            "api/contact",
            200,
            contact_data,
            require_auth=False
        )
        
        if success:
            # Verify response structure
            has_success = 'success' in response and response['success'] is True
            has_message = 'message' in response and len(response['message']) > 0
            self.log_result("Contact Form Response Structure", has_success and has_message,
                          f"Success: {response.get('success')}, Message: '{response.get('message', 'None')}'")
        
        return success

    def test_forgot_password(self):
        """Test forgot password functionality"""
        print("\n🔑 Testing Forgot Password...")
        
        # First register a test user to ensure email exists
        test_email = f"forgot_test_{datetime.now().strftime('%H%M%S')}@test.com"
        register_data = {
            "name": "Forgot Password Test User",
            "email": test_email,
            "password": "TestPass123!",
            "role": "user"
        }
        
        # Register user first
        success, _ = self.run_api_test(
            "Register User for Forgot Password Test",
            "POST",
            "api/auth/register",
            200,
            register_data,
            require_auth=False
        )
        
        if not success:
            self.log_result("Forgot Password Request", False, "Could not register test user")
            return False
            
        # Now test forgot password with existing email
        forgot_data = {
            "email": test_email,
            "phone": "1234567890"
        }
        
        success, response = self.run_api_test(
            "Forgot Password Request",
            "POST", 
            "api/auth/forgotpassword",
            200,
            forgot_data,
            require_auth=False
        )
        
        if success:
            # Verify response structure
            has_success = 'success' in response and response['success'] is True
            has_message = 'message' in response and len(response['message']) > 0
            self.log_result("Forgot Password Response Structure", has_success and has_message,
                          f"Success: {response.get('success')}, Message: '{response.get('message', 'None')}'")
        
        return success

    def test_jamaica_parishes(self):
        """Test Jamaica parishes endpoint"""
        print("\n🏝️ Testing Jamaica Parishes...")
        
        success, response = self.run_api_test(
            "Get Jamaica Parishes",
            "GET",
            "api/parishes",
            200,
            require_auth=False
        )
        
        if success:
            # Verify response structure and data
            has_parishes = 'parishes' in response
            if has_parishes:
                parishes = response['parishes']
                has_14_parishes = len(parishes) == 14
                
                # Check if all parishes have required fields
                valid_parishes = all('id' in p and 'name' in p and 'region' in p for p in parishes)
                
                # Check for some expected parishes
                parish_names = [p['name'] for p in parishes]
                has_kingston = 'Kingston' in parish_names
                has_st_andrew = 'St. Andrew' in parish_names
                
                self.log_result("Jamaica Parishes Structure", 
                              has_parishes and has_14_parishes and valid_parishes and has_kingston and has_st_andrew,
                              f"Count: {len(parishes)}, Valid structure: {valid_parishes}, Has Kingston: {has_kingston}")
            else:
                self.log_result("Jamaica Parishes Structure", False, "Missing 'parishes' key in response")
        
        return success

    def test_admin_analytics(self):
        """Test admin analytics dashboard"""
        print("\n📊 Testing Admin Analytics...")
        
        # Use the provided admin token
        admin_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6ImUyZDkwMTZiLWFkMTctNDVhOC1iNzc3LTc5NzZmOTBkOTcyOCIsInJvbGUiOiJhZG1pbiIsImV4cCI6MTc3Mzk0Mzc3OH0.LnjBI3WsjyWm_B8RlD_Mtj4YNzy2hp7TnCOFSUPmODQ"
        
        # Save current token
        original_token = self.token
        self.token = admin_token
        
        success, response = self.run_api_test(
            "Admin Analytics Dashboard",
            "GET",
            "api/admin/analytics", 
            200,
            require_auth=True
        )
        
        if success:
            # Verify comprehensive analytics structure
            expected_sections = ['users', 'requests', 'offers', 'revenue', 'recent_transactions']
            has_all_sections = all(section in response for section in expected_sections)
            
            if has_all_sections:
                # Check users section
                users = response['users']
                has_user_stats = 'total' in users and 'new_last_30_days' in users and 'by_role' in users
                
                # Check revenue section  
                revenue = response['revenue']
                has_revenue_stats = 'total' in revenue and 'last_30_days' in revenue and 'by_type' in revenue
                
                # Check recent transactions
                transactions = response['recent_transactions']
                is_transaction_list = isinstance(transactions, list)
                
                self.log_result("Admin Analytics Structure",
                              has_all_sections and has_user_stats and has_revenue_stats and is_transaction_list,
                              f"Sections: {list(response.keys())}, Users total: {users.get('total')}, Revenue: ${revenue.get('total', 0)}")
            else:
                missing = set(expected_sections) - set(response.keys())
                self.log_result("Admin Analytics Structure", False, f"Missing sections: {missing}")
        
        # Restore original token
        self.token = original_token
        return success

    def test_notifications(self):
        """Test notifications system"""
        print("\n🔔 Testing Notifications...")
        
        if not self.token:
            self.log_result("User Notifications", False, "No auth token")
            return False
        
        success, response = self.run_api_test(
            "Get User Notifications",
            "GET",
            "api/notifications",
            200,
            require_auth=True
        )
        
        if success:
            # Verify response structure
            has_notifications = 'notifications' in response
            has_unread_count = 'unread_count' in response
            
            if has_notifications:
                notifications = response['notifications']
                is_list = isinstance(notifications, list)
                unread_count = response.get('unread_count', 0)
                
                self.log_result("Notifications Structure",
                              has_notifications and has_unread_count and is_list,
                              f"Count: {len(notifications)}, Unread: {unread_count}, Is list: {is_list}")
            else:
                self.log_result("Notifications Structure", False, "Missing 'notifications' key in response")
        
        return success

    def test_map_data_endpoint(self):
        """Test /api/map/data endpoint"""
        print("\n🗺️ Testing Map Data Endpoint...")
        
        if not self.token:
            self.log_result("Map Data", False, "No auth token")
            return False
            
        success, response = self.run_api_test(
            "Get Map Data",
            "GET",
            "map/data",
            200
        )
        
        if success:
            # Verify response structure
            required_keys = ['users', 'requests', 'live_volunteers']
            has_all_keys = all(key in response for key in required_keys)
            
            if has_all_keys:
                users = response['users']
                requests = response['requests']
                live_volunteers = response['live_volunteers']
                
                # Verify data types
                is_users_list = isinstance(users, list)
                is_requests_list = isinstance(requests, list)
                is_live_volunteers_list = isinstance(live_volunteers, list)
                
                self.log_result("Map Data Structure", 
                              has_all_keys and is_users_list and is_requests_list and is_live_volunteers_list,
                              f"Users: {len(users)}, Requests: {len(requests)}, Live Volunteers: {len(live_volunteers)}")
            else:
                missing = set(required_keys) - set(response.keys())
                self.log_result("Map Data Structure", False, f"Missing keys: {missing}")
        
        return success

    def test_volunteer_location_endpoints(self):
        """Test volunteer location tracking endpoints"""
        print("\n📍 Testing Volunteer Location Tracking...")
        
        if not self.token:
            self.log_result("Volunteer Location Tests", False, "No auth token")
            return False
        
        # First, create a volunteer user for testing
        volunteer_email = f"volunteer_test_{datetime.now().strftime('%H%M%S')}@test.com"
        volunteer_data = {
            "name": "Test Volunteer",
            "email": volunteer_email,
            "password": "TestPass123!",
            "role": "volunteer"
        }
        
        success, response = self.run_api_test(
            "Create Volunteer User",
            "POST",
            "auth/register",
            200,
            volunteer_data,
            require_auth=False
        )
        
        if not success:
            self.log_result("Volunteer Location Tests", False, "Could not create volunteer user")
            return False
        
        # Save volunteer token
        volunteer_token = response['token']
        original_token = self.token
        self.token = volunteer_token
        
        # Test location status (should be false initially)
        success1, status_response = self.run_api_test(
            "Get Location Status",
            "GET",
            "volunteer/location/status",
            200
        )
        
        if success1:
            is_sharing = status_response.get('is_sharing', True)  # Should be False initially
            self.log_result("Initial Location Status", not is_sharing, 
                          f"Is sharing: {is_sharing}")
        
        # Test location update
        location_data = {
            "latitude": 18.1096,  # Jamaica center
            "longitude": -77.2975,
            "accuracy": 10.0
        }
        
        success2, _ = self.run_api_test(
            "Update Volunteer Location",
            "POST",
            "volunteer/location",
            200,
            location_data
        )
        
        # Test location toggle (turn on)
        toggle_data = {"is_active": True}
        success3, _ = self.run_api_test(
            "Toggle Location Sharing On",
            "POST",
            "volunteer/location/toggle",
            200,
            toggle_data
        )
        
        # Test location status again (should be true now)
        success4, status_response2 = self.run_api_test(
            "Get Location Status After Toggle",
            "GET",
            "volunteer/location/status",
            200
        )
        
        if success4:
            is_sharing_after = status_response2.get('is_sharing', False)
            has_coordinates = 'latitude' in status_response2 and 'longitude' in status_response2
            self.log_result("Location Status After Toggle", is_sharing_after and has_coordinates,
                          f"Is sharing: {is_sharing_after}, Has coords: {has_coordinates}")
        
        # Test live volunteers endpoint
        success5, live_response = self.run_api_test(
            "Get Live Volunteers",
            "GET",
            "map/live-volunteers",
            200
        )
        
        if success5:
            has_volunteers = 'volunteers' in live_response and 'count' in live_response
            volunteers = live_response.get('volunteers', [])
            count = live_response.get('count', 0)
            self.log_result("Live Volunteers Response", has_volunteers,
                          f"Count: {count}, Volunteers list length: {len(volunteers)}")
        
        # Test location toggle (turn off)
        toggle_off_data = {"is_active": False}
        success6, _ = self.run_api_test(
            "Toggle Location Sharing Off",
            "POST",
            "volunteer/location/toggle",
            200,
            toggle_off_data
        )
        
        # Restore original token
        self.token = original_token
        
        return success1 and success2 and success3 and success4 and success5 and success6

    def test_admin_login(self):
        """Test admin login with provided credentials"""
        print("\n👑 Testing Admin Login...")
        
        admin_data = {
            "email": "admin@jamaicacare.com",
            "password": "admin123"
        }
        
        success, response = self.run_api_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            admin_data,
            require_auth=False
        )
        
        if success:
            # Verify admin role
            user = response.get('user', {})
            is_admin = user.get('role') == 'admin'
            has_token = 'token' in response
            
            self.log_result("Admin Login Verification", is_admin and has_token,
                          f"Role: {user.get('role')}, Has token: {has_token}")
            
            if is_admin and has_token:
                # Save admin token for potential future use
                self.admin_token = response['token']
        
        return success

    def test_volunteer_my_requests_endpoint(self):
        """Test volunteer my-requests endpoint"""
        print("\n🔍 Testing Volunteer My Requests Endpoint...")
        
        success, response = self.run_api_test(
            "Get Volunteer My Requests",
            "GET",
            "volunteer/my-requests",
            200
        )
        
        if success:
            if isinstance(response, list):
                return self.log_result("Volunteer My Requests API", True, f"Returned {len(response)} requests")
            else:
                return self.log_result("Volunteer My Requests API", False, "Response is not a list")
        else:
            return self.log_result("Volunteer My Requests API", False, "API call failed")

    def test_offers_complete_endpoint(self):
        """Test offers complete endpoint"""
        print("\n🔍 Testing Offers Complete Endpoint...")
        
        # First get existing offers to find a valid offer_id
        success, offers_data = self.run_api_test(
            "Get Offers (to find offer_id)",
            "GET", 
            "offers",
            200
        )
        
        if success and offers_data and len(offers_data) > 0:
            # Try to complete the first offer
            offer_id = offers_data[0].get('id')
            if offer_id:
                success, response = self.run_api_test(
                    f"Complete Offer {offer_id}",
                    "POST",
                    f"offers/{offer_id}/complete",
                    200
                )
                return self.log_result("Offers Complete API", success, f"Tested with offer ID: {offer_id}")
        
        # If no offers exist, test with dummy ID to check endpoint structure
        success, response = self.run_api_test(
            "Complete Offer (dummy ID)",
            "POST", 
            "offers/dummy-offer-id/complete",
            404  # Expected 404 for non-existent offer
        )
        return self.log_result("Offers Complete API Structure", success, "Endpoint exists and returns proper 404")

    def run_all_tests(self):
        """Run all Jamaica Care system tests"""
        print("🚀 Starting Jamaica Care Backend Tests - Jamaica Care Platform Updates")
        print("=" * 60)
        
        # Setup
        if not self.setup_test_user():
            print("❌ Failed to setup test user, continuing with limited tests...")
        
        # PRIORITY TESTS - New Features to Test
        print("\n🎯 PRIORITY: Testing New Jamaica Care Features")
        self.test_admin_login()
        self.test_volunteer_my_requests_endpoint()
        self.test_offers_complete_endpoint()
        
        # Core functionality tests
        print("\n🔧 CORE: Testing Core Features")
        self.test_contact_form()
        self.test_forgot_password() 
        self.test_jamaica_parishes()
        self.test_notifications()
        
        # Payment and auth tests
        print("\n💰 PAYMENTS: Testing Payment Features")
        self.test_payment_plans()
        self.test_google_oauth_callback()
        self.test_chat_api()
        self.test_stripe_integration()
        self.test_paypal_integration()
        self.test_donations()
        self.test_user_payments()
        self.test_featured_request_payment()
        
        # Results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        if success_rate < 70:
            print("⚠️  WARNING: Low success rate detected")
            
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": success_rate,
            "test_results": self.test_results
        }

def main():
    """Main test execution"""
    print("Jamaica Care API Testing")
    print("Testing against: https://work-continuity-10.preview.emergentagent.com")
    print()
    
    tester = JamaicaCareTester()
    results = tester.run_all_tests()
    
    # Return appropriate exit code
    return 0 if results["success_rate"] >= 70 else 1

if __name__ == "__main__":
    sys.exit(main())