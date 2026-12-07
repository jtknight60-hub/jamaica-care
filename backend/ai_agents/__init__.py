"""
AI Agents for Jamaica Care
Provides intelligent automation for help matching, triage, coaching, and more.
"""
import os
import json
import logging
from services.llm_client import complete_chat
from typing import List, Dict, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

get_llm_chat()


def get_llm_chat(system_message: str, session_id: str = "default"):
    """Create an LLM chat instance with the given system message"""
    if not EMERGENT_API_KEY:
        logger.warning("EMERGENT_LLM_KEY not set")
        return None
    
    try:
        from emergentintegrations.llm.chat import LlmChat
        
        llm = LlmChat(
            api_key=EMERGENT_API_KEY,
            session_id=session_id,
            system_message=system_message
        ).with_model("openai", "gpt-4o-mini")
        
        return llm
    except ImportError:
        logger.error("emergentintegrations not installed")
        return None
    except Exception as e:
        logger.error(f"Failed to create LLM instance: {e}")
        return None


async def call_llm(
    system_message: str,
    user_message: str,
    session_id: str = None
) -> Optional[str]:
    """Make an AI call using the shared LLM client."""

    return await complete_chat(system_message, user_message)

    import uuid
    session = session_id or str(uuid.uuid4())
    
    llm = get_llm_chat(system_message, session)
    if not llm:
        return None
    
    try:
        from emergentintegrations.llm.chat import UserMessage
        response = await llm.send_message(UserMessage(text=user_message))
        return response
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        return None


# ============================================================
# AGENT 1: SMART HELP MATCHING AGENT
# ============================================================

HELP_MATCHING_PROMPT = """You are the Jamaica Care Help Matching Agent. Your job is to analyze help requests and volunteer profiles to find the best matches.

When given a help request and a list of volunteers, you must:
1. Consider the volunteer's skills and how they match the request category
2. Consider proximity (same parish is preferred)
3. Consider volunteer availability and past performance
4. Consider urgency level of the request

Return a JSON response with this exact format:
{
    "matches": [
        {
            "volunteer_id": "uuid",
            "match_score": 0-100,
            "reasons": ["reason1", "reason2"],
            "priority": 1
        }
    ],
    "recommendation": "Brief explanation of top match"
}

Always return valid JSON only, no other text."""


async def match_volunteers_to_request(
    request_data: Dict,
    volunteers: List[Dict]
) -> Dict:
    """
    Smart matching of volunteers to a help request.
    Returns ranked list of volunteers with match scores.
    """
    if not volunteers:
        return {"matches": [], "recommendation": "No volunteers available"}
    
    # Build context for LLM
    request_info = f"""
Help Request:
- Title: {request_data.get('title', 'Unknown')}
- Category: {request_data.get('category', 'general')}
- Description: {request_data.get('description', '')}
- Parish: {request_data.get('parish', 'Unknown')}
- Urgency: {request_data.get('urgency', 'medium')}
"""
    
    volunteers_info = "Available Volunteers:\n"
    for v in volunteers[:20]:  # Limit to 20 for token efficiency
        volunteers_info += f"""
- ID: {v.get('id')}
  Name: {v.get('name')}
  Parish: {v.get('parish', 'Unknown')}
  Skills: {', '.join(v.get('skills', [])) if v.get('skills') else 'General'}
  Rating: {v.get('rating', 'N/A')}
  Completed Tasks: {v.get('completed_tasks', 0)}
"""
    
    user_message = f"{request_info}\n{volunteers_info}\n\nFind the best volunteer matches for this request."
    
    response = await call_llm(HELP_MATCHING_PROMPT, user_message)
    
    if not response:
        # Fallback: simple matching by parish
        parish_matches = [v for v in volunteers if v.get('parish') == request_data.get('parish')]
        if parish_matches:
            return {
                "matches": [{"volunteer_id": v['id'], "match_score": 70, "reasons": ["Same parish"], "priority": i+1} for i, v in enumerate(parish_matches[:5])],
                "recommendation": "Matched by location (AI unavailable)"
            }
        return {
            "matches": [{"volunteer_id": v['id'], "match_score": 50, "reasons": ["Available"], "priority": i+1} for i, v in enumerate(volunteers[:5])],
            "recommendation": "Random selection (AI unavailable)"
        }
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON from LLM: {response}")
        return {"matches": [], "recommendation": "Failed to parse AI response"}


# ============================================================
# AGENT 2: REQUEST TRIAGE AGENT
# ============================================================

REQUEST_TRIAGE_PROMPT = """You are the Jamaica Care Request Triage Agent. Your job is to analyze incoming help requests and categorize them appropriately.

For each request, you must determine:
1. Category (medical, transportation, food, housing, education, emergency, companionship, errands, childcare, eldercare, disability_support, mental_health, legal, financial, other)
2. Urgency level (emergency, high, medium, low)
3. Estimated effort (quick: <1hr, moderate: 1-3hrs, significant: 3+hrs)
4. Skills required
5. Safety flags (any concerns about the request)

Return a JSON response with this exact format:
{
    "category": "category_name",
    "urgency": "level",
    "effort": "quick|moderate|significant",
    "required_skills": ["skill1", "skill2"],
    "safety_flags": [],
    "summary": "One sentence summary",
    "auto_approve": true/false,
    "reason": "Brief explanation"
}

Flag as emergency if: medical emergency, safety threat, or immediate danger.
Always return valid JSON only, no other text."""


async def triage_request(
    title: str,
    description: str,
    user_parish: str = None
) -> Dict:
    """
    Analyze and triage a help request.
    Returns categorization, urgency, and recommendations.
    """
    user_message = f"""
New Help Request:
Title: {title}
Description: {description}
Location: {user_parish or 'Not specified'}

Analyze this request and provide triage information.
"""
    
    response = await call_llm(REQUEST_TRIAGE_PROMPT, user_message)
    
    if not response:
        # Fallback: basic keyword matching
        title_lower = title.lower()
        desc_lower = description.lower()
        
        urgency = "medium"
        category = "other"
        
        # Emergency keywords
        if any(word in title_lower + desc_lower for word in ['emergency', 'urgent', 'hospital', 'accident', 'danger', 'help now']):
            urgency = "emergency"
        elif any(word in title_lower + desc_lower for word in ['soon', 'today', 'asap', 'quickly']):
            urgency = "high"
        
        # Category keywords
        if any(word in title_lower + desc_lower for word in ['medical', 'doctor', 'medicine', 'hospital', 'health']):
            category = "medical"
        elif any(word in title_lower + desc_lower for word in ['ride', 'transport', 'drive', 'car', 'pickup']):
            category = "transportation"
        elif any(word in title_lower + desc_lower for word in ['food', 'grocery', 'meal', 'hungry']):
            category = "food"
        
        return {
            "category": category,
            "urgency": urgency,
            "effort": "moderate",
            "required_skills": [],
            "safety_flags": [],
            "summary": title[:100],
            "auto_approve": True,
            "reason": "Basic triage (AI unavailable)"
        }
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON from LLM: {response}")
        return {
            "category": "other",
            "urgency": "medium",
            "effort": "moderate",
            "required_skills": [],
            "safety_flags": [],
            "summary": title[:100],
            "auto_approve": True,
            "reason": "Failed to parse AI response"
        }


# ============================================================
# AGENT 3: SOS RESPONSE AGENT
# ============================================================

SOS_RESPONSE_PROMPT = """You are the Jamaica Care Emergency SOS Response Agent. You help people during emergencies by gathering critical information quickly and calmly.

Your priorities:
1. Stay calm and reassuring
2. Gather essential information: location, nature of emergency, number of people involved
3. Provide immediate safety instructions if needed
4. Guide them through what will happen next

Always respond in a calm, professional manner. Be concise but caring.
If they seem in immediate danger, prioritize safety instructions.

For life-threatening emergencies, remind them to also call 119 (Jamaica Emergency).

Keep responses brief (2-3 sentences max) to get critical info quickly."""


async def handle_sos_message(
    user_message: str,
    conversation_history: List[Dict] = None,
    user_location: str = None,
    session_id: str = None
) -> Dict:
    """
    Handle an SOS emergency conversation.
    Returns response and any extracted information.
    """
    context = ""
    if user_location:
        context += f"User's registered location: {user_location}\n"
    
    if conversation_history:
        context += "Previous messages:\n"
        for msg in conversation_history[-5:]:  # Last 5 messages
            role = "User" if msg.get('role') == 'user' else "Agent"
            context += f"{role}: {msg.get('content', '')}\n"
    
    full_message = f"{context}\nUser's current message: {user_message}"
    
    response = await call_llm(SOS_RESPONSE_PROMPT, full_message, session_id=session_id)
    
    if not response:
        return {
            "response": "I understand you need help. Please tell me your exact location and what's happening. If this is a life-threatening emergency, please also call 119.",
            "extracted_info": {},
            "urgency": "high"
        }
    
    # Try to extract structured info from the conversation
    extracted = {
        "location_mentioned": user_location or "unknown",
        "timestamp": datetime.utcnow().isoformat()
    }
    
    return {
        "response": response,
        "extracted_info": extracted,
        "urgency": "emergency"
    }


# ============================================================
# AGENT 4: VOLUNTEER COACH AGENT
# ============================================================

VOLUNTEER_COACH_PROMPT = """You are the Jamaica Care Volunteer Coach. You guide new volunteers through their journey, answer questions about volunteering, and provide encouragement.

Your knowledge includes:
- How to sign up and get verified
- Training requirements and certification
- How to find and accept help requests
- Best practices for helping community members
- Safety guidelines
- How to earn points and badges
- How to use the app features

Be friendly, encouraging, and helpful. Use simple language.
Keep responses concise (2-4 sentences) unless they ask for detailed explanations.
Always encourage them to make a positive impact in their community."""


async def coach_volunteer(
    question: str,
    volunteer_info: Dict = None,
    conversation_history: List[Dict] = None,
    session_id: str = None
) -> str:
    """
    Provide coaching and guidance to volunteers.
    """
    context = ""
    if volunteer_info:
        context += f"""
Volunteer Info:
- Name: {volunteer_info.get('name', 'Volunteer')}
- Training Completed: {volunteer_info.get('training_completed', False)}
- Tasks Completed: {volunteer_info.get('tasks_completed', 0)}
- Level: {volunteer_info.get('level', 1)}
"""
    
    if conversation_history:
        context += "\nRecent conversation:\n"
        for msg in conversation_history[-3:]:
            role = "Volunteer" if msg.get('role') == 'user' else "Coach"
            context += f"{role}: {msg.get('content', '')}\n"
    
    full_message = f"{context}\nVolunteer's question: {question}"
    
    response = await call_llm(VOLUNTEER_COACH_PROMPT, full_message, session_id=session_id)
    
    if not response:
        return "I'm here to help you on your volunteer journey! You can start by completing your training in the Volunteer section, then browse help requests in your area. Every small act of kindness makes a big difference! 🇯🇲"
    
    return response


# ============================================================
# AGENT 5: DONATION ASSISTANT AGENT
# ============================================================

DONATION_ASSISTANT_PROMPT = """You are the Jamaica Care Donation Assistant. You help donors understand their impact and guide them through the donation process.

Your knowledge includes:
- How donations are used (helping community members, supporting volunteers, platform maintenance)
- Impact statistics (how many people helped, success stories)
- Donation options (one-time, monthly, sponsor a request)
- Tax benefits of donating
- Transparency about fund allocation

Be warm, grateful, and informative. Show donors how their contribution makes a real difference.
Keep responses concise but impactful.
Always thank them for their generosity and interest in helping Jamaica."""


DONATION_SUGGESTION_PROMPT = """You are the Jamaica Care Donation Advisor. Based on the conversation context and donor's interests, suggest an appropriate donation amount.

Consider:
1. What the donor mentioned wanting to support (specific needs, parishes, causes)
2. Their apparent budget comfort level from the conversation
3. Impact tiers: $5=helps 1 person, $25=covers transport, $50=week of meals, $100=emergency fund

Return a JSON response:
{
    "suggested_amount": 25,
    "reason": "Brief personalized reason based on conversation",
    "impact": "What this amount achieves",
    "alternatives": [10, 50],
    "monthly_option": true
}

Always return valid JSON only. Keep reason under 50 words."""


async def assist_donor(
    question: str,
    donation_stats: Dict = None,
    session_id: str = None
) -> str:
    """
    Assist potential or existing donors with questions.
    """
    context = ""
    if donation_stats:
        context += f"""
Platform Impact:
- Total People Helped: {donation_stats.get('people_helped', 0)}
- Active Volunteers: {donation_stats.get('volunteers', 0)}
- Requests Completed: {donation_stats.get('completed_requests', 0)}
- Total Donations: ${donation_stats.get('total_donations', 0):.2f}
"""
    
    full_message = f"{context}\nDonor's question: {question}"
    
    response = await call_llm(DONATION_ASSISTANT_PROMPT, full_message, session_id=session_id)
    
    if not response:
        return "Thank you for your interest in supporting Jamaica Care! Your donation helps us connect volunteers with community members in need across Jamaica's 14 parishes. Every dollar goes directly to supporting our mission. Would you like to make a one-time donation or set up monthly giving?"
    
    return response


async def suggest_donation_amount(
    conversation_context: str,
    donor_interests: List[str] = None,
    session_id: str = None
) -> Dict:
    """
    Suggest an appropriate donation amount based on conversation context.
    Returns a personalized suggestion with impact explanation.
    """
    interests_str = ", ".join(donor_interests) if donor_interests else "general support"
    
    user_message = f"""
Conversation context: {conversation_context}
Donor interests: {interests_str}

Based on this, suggest an appropriate donation amount.
"""
    
    response = await call_llm(DONATION_SUGGESTION_PROMPT, user_message, session_id=session_id)
    
    if not response:
        # Fallback suggestion
        return {
            "suggested_amount": 25,
            "reason": "This amount helps provide transportation for community members in need.",
            "impact": "Covers 5 trips for elderly or disabled individuals to medical appointments",
            "alternatives": [10, 50, 100],
            "monthly_option": True
        }
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON from donation suggestion: {response}")
        return {
            "suggested_amount": 25,
            "reason": "A meaningful contribution to help our community.",
            "impact": "Supports multiple help requests",
            "alternatives": [10, 50],
            "monthly_option": True
        }


# ============================================================
# AGENT 6: CONTENT MODERATION AGENT
# ============================================================

CONTENT_MODERATION_PROMPT = """You are the Jamaica Care Content Moderation Agent. You review user-generated content to ensure community safety.

Flag content that contains:
1. Hate speech, discrimination, or harassment
2. Personal attacks or bullying
3. Spam or scam attempts
4. Personal information exposure (phone numbers, addresses)
5. Inappropriate or explicit content
6. Requests that seem fraudulent
7. Violence or threats

Return a JSON response:
{
    "approved": true/false,
    "flags": ["flag1", "flag2"],
    "severity": "none|low|medium|high|critical",
    "action": "approve|review|reject|escalate",
    "reason": "Brief explanation",
    "suggested_edit": "Cleaned version if applicable"
}

Be fair but prioritize community safety. Minor issues can be approved with flags.
Always return valid JSON only."""


async def moderate_content(
    content: str,
    content_type: str = "message"  # message, request, review, comment
) -> Dict:
    """
    Moderate user-generated content.
    Returns approval status and any flags.
    """
    user_message = f"""
Content Type: {content_type}
Content to Review:
{content}

Analyze this content for community safety.
"""
    
    response = await call_llm(CONTENT_MODERATION_PROMPT, user_message)
    
    if not response:
        # Fallback: basic keyword filtering
        flagged_words = ['spam', 'scam', 'kill', 'hate', 'stupid']
        content_lower = content.lower()
        
        flags = [word for word in flagged_words if word in content_lower]
        
        return {
            "approved": len(flags) == 0,
            "flags": flags,
            "severity": "medium" if flags else "none",
            "action": "review" if flags else "approve",
            "reason": f"Flagged words found: {flags}" if flags else "Auto-approved (AI unavailable)"
        }
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {
            "approved": True,
            "flags": [],
            "severity": "none",
            "action": "approve",
            "reason": "Failed to parse AI response, auto-approved"
        }


# ============================================================
# AGENT 7: TRANSLATION AGENT
# ============================================================

TRANSLATION_PROMPT = """You are the Jamaica Care Translation Agent. You translate content between English, Spanish, French, and Jamaican Patois (Creole).

Rules:
1. Maintain the original meaning and tone
2. Keep proper nouns unchanged
3. Preserve formatting (lists, paragraphs)
4. For Patois, use authentic expressions but keep it understandable
5. Be culturally sensitive

Return a JSON response:
{
    "translation": "translated text",
    "source_language": "detected language",
    "target_language": "output language",
    "confidence": 0-100,
    "notes": "any translation notes"
}

Always return valid JSON only."""


async def translate_content(
    content: str,
    target_language: str = "en",  # en, es, fr, patois
    source_language: str = None  # auto-detect if None
) -> Dict:
    """
    Translate content between supported languages.
    """
    source_hint = f"Source language: {source_language}" if source_language else "Auto-detect source language"
    
    user_message = f"""
{source_hint}
Target language: {target_language}

Content to translate:
{content}
"""
    
    response = await call_llm(TRANSLATION_PROMPT, user_message)
    
    if not response:
        return {
            "translation": content,
            "source_language": "unknown",
            "target_language": target_language,
            "confidence": 0,
            "notes": "Translation unavailable (AI offline)"
        }
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {
            "translation": content,
            "source_language": "unknown",
            "target_language": target_language,
            "confidence": 0,
            "notes": "Failed to parse AI response"
        }
