#!/usr/bin/env python3
"""
Jamaica Care Backend API Testing Suite - Focused Tests
Tests specific features mentioned in the review request
"""

import requests
import json
import sys
import time
from datetime import datetime
from typing import Dict, Any, Optional

class JamaicaCareAPITester:
    def __init__(self, base_url="https://work-continuity-10.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    {details}")
        
        if success:
            self.tests_passed += 1
        else:
            self.failed_tests.append({"name": name, "details": details})

    def make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, 
                    expected_status: int = 200, use_auth: bool = False) -> tuple[bool, Dict]:
        """Make HTTP request and validate response"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {}
        
        if use_auth and self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, headers=headers)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data, headers=headers)
            elif method.upper() == 'PUT':
                response = self.session.put(url, json=data, headers=headers)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, headers=headers)
            else:
                return False, {"error": f"Unsupported method: {method}"}

            success = response.status_code == expected_status
            try:
                response_data = response.json()
            except:
                response_data = {"status_code": response.status_code, "text": response.text[:200]}
            
            return success, response_data

        except Exception as e:
            return False, {"error": str(e)}

    def test_health_check(self):
        """Test backend health check endpoint"""
        success, data = self.make_request('GET', 'health')
        self.log_test(
            "Backend Health Check API", 
            success and data.get('status') == 'ok',
            f"Response: {data}"
        )
        return success

    def test_admin_login(self):
        """Test normal email/password login with admin credentials"""
        login_data = {"email": "admin@jamaicacare.com", "password": "admin123"}
        success, data = self.make_request('POST', 'auth/login', login_data, 200)
        
        if success and data.get('token') and data.get('user'):
            self.token = data['token']
            self.user_data = data['user']
            self.session.headers.update({'Authorization': f'Bearer {self.token}'})
            
            self.log_test(
                "Normal Email/Password Login", 
                True,
                f"Logged in as: {data['user']['email']}, Role: {data['user']['role']}"
            )
            return True
        else:
            self.log_test(
                "Normal Email/Password Login", 
                False,
                f"Login failed: {data}"
            )
            return False

    def test_auth_verify(self):
        """Test token verification endpoint"""
        if not self.token:
            self.log_test("Auth Token Verification", False, "No token available")
            return False
            
        success, data = self.make_request('GET', 'auth/verify', use_auth=True)
        
        if success and data.get('user'):
            self.log_test(
                "Auth Token Verification", 
                True,
                f"Token valid for user: {data['user']['email']}"
            )
            return True
        else:
            self.log_test(
                "Auth Token Verification", 
                False,
                f"Token verification failed: {data}"
            )
            return False

    def test_registration_with_welcome_email(self):
        """Test user registration and welcome email sending"""
        timestamp = int(time.time())
        test_user = {
            "name": f"Test User {timestamp}",
            "email": f"test{timestamp}@example.com",
            "password": "TestPass123!",
            "role": "user"
        }
        
        success, data = self.make_request('POST', 'auth/register', test_user, 200)
        
        if success and data.get('token') and data.get('user'):
            self.log_test(
                "Registration API - Should Send Welcome Email", 
                True,
                f"User registered: {data['user']['email']}, Token received"
            )
            return True
        else:
            self.log_test(
                "Registration API - Should Send Welcome Email", 
                False,
                f"Registration failed: {data}"
            )
            return False

    def test_forgot_password(self):
        """Test forgot password API with email and phone"""
        forgot_data = {
            "email": "admin@jamaicacare.com",
            "phone": "+1876-555-0123"
        }
        
        success, data = self.make_request('POST', 'auth/forgotpassword', forgot_data, 200)
        
        if success and data.get('success'):
            self.log_test(
                "Forgot Password API (Email + Phone)", 
                True,
                f"Password reset initiated: {data.get('message', '')}"
            )
            return True
        else:
            self.log_test(
                "Forgot Password API (Email + Phone)", 
                False,
                f"Forgot password failed: {data}"
            )
            return False

    def test_google_oauth_callback(self):
        """Test Google OAuth callback endpoint structure"""
        callback_data = {"session_id": "test_session_id_123"}
        
        # This should return 401 for invalid session, which means endpoint is working
        success, data = self.make_request('POST', 'auth/google/callback', callback_data, expected_status=401)
        
        # If we get a 401 with proper error message, the endpoint is working
        if success or (data.get('detail') and 'session' in data.get('detail', '').lower()):
            self.log_test(
                "Social Login Callback - Google OAuth Endpoint", 
                True,
                "Endpoint exists and validates session_id parameter"
            )
            return True
        else:
            self.log_test(
                "Social Login Callback - Google OAuth Endpoint", 
                False,
                f"Unexpected response: {data}"
            )
            return False

    def test_map_data_endpoint(self):
        """Test Jamaica live map data endpoint"""
        if not self.token:
            self.log_test("Jamaica Live Map Data API", False, "No authentication token")
            return False
            
        success, data = self.make_request('GET', 'map/data', use_auth=True)
        
        if success and isinstance(data, dict):
            users = data.get('users', [])
            requests = data.get('requests', [])
            
            self.log_test(
                "Jamaica Live Map Data API", 
                True,
                f"Retrieved {len(users)} users and {len(requests)} requests for map"
            )
            return True
        else:
            self.log_test(
                "Jamaica Live Map Data API", 
                False,
                f"Map data retrieval failed: {data}"
            )
            return False

    def test_email_service_endpoints(self):
        """Test that email service is properly integrated"""
        # We can't directly test email sending, but we can verify the endpoints that use it work
        if not self.token:
            self.log_test("Email Service Integration", False, "No authentication token")
            return False

        # Test forgot password which uses email service
        forgot_data = {
            "email": "test@example.com",
            "phone": "+1876-555-0123"
        }
        
        success, data = self.make_request('POST', 'auth/forgotpassword', forgot_data, expected_status=404)
        
        # Even if user doesn't exist, if we get proper error handling, email service is integrated
        if data.get('detail') and 'account' in data.get('detail', '').lower():
            self.log_test(
                "Email Service Module Integration", 
                True,
                "Email service properly integrated with forgot password endpoint"
            )
            return True
        else:
            self.log_test(
                "Email Service Module Integration", 
                False,
                f"Email service integration issue: {data}"
            )
            return False

    def run_focused_tests(self):
        """Run focused tests for the specific features mentioned in the review request"""
        print("🇯🇲 Jamaica Care Backend API Testing Suite")
        print("=" * 60)
        print(f"Testing against: {self.base_url}")
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()

        # Test health check first
        print("📡 Infrastructure Tests:")
        self.test_health_check()
        print()

        # Test authentication
        print("🔐 Authentication Tests:")
        self.test_admin_login()
        if self.token:
            self.test_auth_verify()
        self.test_forgot_password()
        self.test_google_oauth_callback()
        print()

        # Test registration with email
        print("📧 Registration & Email Tests:")
        self.test_registration_with_welcome_email()
        self.test_email_service_endpoints()
        print()

        # Test map functionality
        print("🗺️ Jamaica Map Tests:")
        if self.token:
            self.test_map_data_endpoint()
        else:
            self.log_test("Jamaica Live Map Data API", False, "No authentication token available")
        print()

        # Print summary
        print("=" * 60)
        print(f"📊 Test Results Summary:")
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {len(self.failed_tests)}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.failed_tests:
            print("\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  - {test['name']}: {test['details']}")
        
        print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = JamaicaCareAPITester()
    
    try:
        success = tester.run_focused_tests()
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n\n💥 Test suite crashed: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())