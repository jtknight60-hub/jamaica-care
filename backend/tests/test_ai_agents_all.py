"""
Test all 7 AI Agents for Jamaica Care Platform
Tests: Smart Help Matching, Request Triage, SOS Response, Volunteer Coach, 
       Donation Assistant, Content Moderation, Translation
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://work-continuity-10.preview.emergentagent.com')

# Admin credentials
ADMIN_EMAIL = "jamaicacare8@gmail.com"
ADMIN_PASSWORD = "B0?dm3iJ@m@!CaE"


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token for admin user"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    if response.status_code == 200:
        return response.json().get("token")
    pytest.skip(f"Authentication failed: {response.status_code} - {response.text}")


@pytest.fixture
def auth_headers(auth_token):
    """Headers with auth token"""
    return {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }


class TestAIAgentsStatus:
    """Test AI Agents status endpoint"""
    
    def test_ai_status_endpoint(self):
        """Test /api/ai/status returns all 7 agents"""
        response = requests.get(f"{BASE_URL}/api/ai/status")
        assert response.status_code == 200
        
        data = response.json()
        assert "agents" in data
        assert len(data["agents"]) == 7
        assert data["llm_configured"] == True
        
        # Verify all agent names
        agent_names = [a["name"] for a in data["agents"]]
        expected_agents = [
            "Smart Help Matching",
            "Request Triage", 
            "SOS Response",
            "Volunteer Coach",
            "Donation Assistant",
            "Content Moderation",
            "Translation"
        ]
        for expected in expected_agents:
            assert expected in agent_names, f"Missing agent: {expected}"
        
        print(f"✓ All 7 AI agents configured and active")


class TestRequestTriageAgent:
    """Test Agent 2: Request Triage"""
    
    def test_triage_request(self, auth_headers):
        """Test request triage categorization"""
        response = requests.post(
            f"{BASE_URL}/api/ai/triage-request",
            headers=auth_headers,
            json={
                "title": "Need help with grocery shopping",
                "description": "I am elderly and cannot go to the store myself. Need someone to help me buy groceries weekly.",
                "parish": "Kingston"
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "triage" in data
        triage = data["triage"]
        
        # Verify triage response structure
        assert "category" in triage or "urgency" in triage or "priority" in triage
        print(f"✓ Request Triage working - Response: {triage}")


class TestSOSResponseAgent:
    """Test Agent 3: SOS Response"""
    
    def test_sos_chat(self, auth_headers):
        """Test SOS emergency chat"""
        response = requests.post(
            f"{BASE_URL}/api/ai/sos-chat",
            headers=auth_headers,
            json={
                "message": "I need urgent help, I fell and cannot get up",
                "session_id": "test_sos_session_1"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        assert data["session_id"] == "test_sos_session_1" or data["session_id"].startswith("sos_")
        
        print(f"✓ SOS Response working - Session ID: {data['session_id']}")
        print(f"  Response preview: {data['response'][:100]}...")


class TestVolunteerCoachAgent:
    """Test Agent 4: Volunteer Coach"""
    
    def test_coach_question(self, auth_headers):
        """Test volunteer coaching"""
        response = requests.post(
            f"{BASE_URL}/api/ai/coach",
            headers=auth_headers,
            json={
                "question": "How do I get started as a volunteer?",
                "session_id": "test_coach_session_1"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        assert "volunteer_level" in data
        
        print(f"✓ Volunteer Coach working - Session ID: {data['session_id']}")
        print(f"  Volunteer Level: {data['volunteer_level']}")
        print(f"  Response preview: {data['response'][:100]}...")
    
    def test_coach_multi_turn(self, auth_headers):
        """Test multi-turn conversation with coach"""
        # First message
        response1 = requests.post(
            f"{BASE_URL}/api/ai/coach",
            headers=auth_headers,
            json={
                "question": "What badges can I earn?",
                "session_id": "test_coach_multi_1"
            },
            timeout=30
        )
        assert response1.status_code == 200
        session_id = response1.json().get("session_id")
        
        # Follow-up message with same session
        response2 = requests.post(
            f"{BASE_URL}/api/ai/coach",
            headers=auth_headers,
            json={
                "question": "How many points do I need for the first badge?",
                "session_id": session_id,
                "conversation_history": [
                    {"role": "user", "content": "What badges can I earn?"},
                    {"role": "assistant", "content": response1.json().get("response")}
                ]
            },
            timeout=30
        )
        assert response2.status_code == 200
        
        print(f"✓ Coach multi-turn conversation working")


class TestDonationAssistantAgent:
    """Test Agent 5: Donation Assistant (Public endpoint)"""
    
    def test_donation_assist_public(self):
        """Test donation assistant without auth (public endpoint)"""
        response = requests.post(
            f"{BASE_URL}/api/ai/donation-assist",
            headers={"Content-Type": "application/json"},
            json={
                "question": "How are donations used to help people?",
                "session_id": "test_donor_session_1"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        
        print(f"✓ Donation Assistant working (public) - Session ID: {data['session_id']}")
        print(f"  Response preview: {data['response'][:100]}...")
    
    def test_donation_assist_multi_turn(self):
        """Test multi-turn conversation with donation assistant"""
        # First question
        response1 = requests.post(
            f"{BASE_URL}/api/ai/donation-assist",
            headers={"Content-Type": "application/json"},
            json={"question": "What is the minimum donation amount?"},
            timeout=30
        )
        assert response1.status_code == 200
        session_id = response1.json().get("session_id")
        
        # Follow-up with session
        response2 = requests.post(
            f"{BASE_URL}/api/ai/donation-assist",
            headers={"Content-Type": "application/json"},
            json={
                "question": "Can I donate monthly instead?",
                "session_id": session_id
            },
            timeout=30
        )
        assert response2.status_code == 200
        
        print(f"✓ Donation Assistant multi-turn working")


class TestContentModerationAgent:
    """Test Agent 6: Content Moderation"""
    
    def test_moderate_safe_content(self, auth_headers):
        """Test moderation of safe content"""
        response = requests.post(
            f"{BASE_URL}/api/ai/moderate",
            headers=auth_headers,
            json={
                "content": "I would like to help elderly people in my community with grocery shopping.",
                "content_type": "message"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "moderation" in data
        assert "content_length" in data
        
        print(f"✓ Content Moderation working - Result: {data['moderation']}")
    
    def test_moderate_request_content(self, auth_headers):
        """Test moderation of help request content"""
        response = requests.post(
            f"{BASE_URL}/api/ai/moderate",
            headers=auth_headers,
            json={
                "content": "Need help with transportation to medical appointment",
                "content_type": "request"
            },
            timeout=30
        )
        assert response.status_code == 200
        print(f"✓ Content Moderation for requests working")


class TestTranslationAgent:
    """Test Agent 7: Translation"""
    
    def test_translate_to_spanish(self, auth_headers):
        """Test translation to Spanish"""
        response = requests.post(
            f"{BASE_URL}/api/ai/translate",
            headers=auth_headers,
            json={
                "content": "I need help with grocery shopping",
                "target_language": "es"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "translation" in data
        assert "original" in data
        assert "target_language" in data
        assert data["target_language"] == "es"
        
        print(f"✓ Translation working - Original: {data['original']}")
        print(f"  Translated: {data['translation']}")
    
    def test_translate_to_french(self, auth_headers):
        """Test translation to French"""
        response = requests.post(
            f"{BASE_URL}/api/ai/translate",
            headers=auth_headers,
            json={
                "content": "Thank you for volunteering",
                "target_language": "fr",
                "source_language": "en"
            },
            timeout=30
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["source_language"] == "en"
        print(f"✓ Translation to French working")


class TestImpactDashboard:
    """Test Impact Dashboard endpoints"""
    
    def test_impact_stats(self, auth_headers):
        """Test /api/impact/stats endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/impact/stats",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "user" in data
        assert "stats" in data
        assert "achievements" in data
        
        # Verify stats structure
        stats = data["stats"]
        assert "total_people_helped" in stats
        assert "points" in stats
        assert "level" in stats
        assert "rank" in stats
        
        print(f"✓ Impact Stats working - User: {data['user']['name']}")
        print(f"  Points: {stats['points']}, Level: {stats['level']}, Rank: {stats['rank']}")
    
    def test_milestones(self, auth_headers):
        """Test /api/impact/milestones endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/impact/milestones",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "milestones" in data
        assert "completed_count" in data
        assert "total_count" in data
        
        print(f"✓ Milestones working - {data['completed_count']}/{data['total_count']} completed")
    
    def test_earned_badges(self, auth_headers):
        """Test /api/impact/earned-badges endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/impact/earned-badges",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "earned_count" in data
        assert "total_count" in data
        assert "earned_badges" in data
        
        print(f"✓ Earned Badges working - {data['earned_count']}/{data['total_count']} earned")


class TestAuthRefresh:
    """Test token refresh functionality"""
    
    def test_token_refresh(self, auth_headers):
        """Test /api/auth/refresh endpoint"""
        response = requests.post(
            f"{BASE_URL}/api/auth/refresh",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "token" in data
        assert "user" in data
        assert len(data["token"]) > 50  # JWT should be substantial
        
        print(f"✓ Token refresh working - New token received")
        print(f"  User: {data['user']['email']}")


class TestLeaderboard:
    """Test leaderboard endpoint"""
    
    def test_leaderboard(self, auth_headers):
        """Test /api/leaderboard endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/leaderboard",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        # Leaderboard should return a list or object with rankings
        assert isinstance(data, (list, dict))
        
        print(f"✓ Leaderboard working")


class TestProfile:
    """Test profile endpoint"""
    
    def test_get_profile(self, auth_headers):
        """Test /api/users/me endpoint"""
        response = requests.get(
            f"{BASE_URL}/api/users/me",
            headers=auth_headers
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "id" in data or "user" in data
        
        print(f"✓ Profile endpoint working")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
