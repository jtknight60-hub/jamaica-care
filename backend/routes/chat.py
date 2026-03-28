"""
Chat routes - AI chatbot functionality
"""
import os
import logging
from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from database import get_db
from models import ChatMessage, User
from schemas import ChatRequest
from utils import get_optional_user

router = APIRouter(prefix="/api/chat", tags=["Chat"])
logger = logging.getLogger(__name__)

# System prompt for the chatbot
SYSTEM_PROMPT = """You are Jamaica Care's helpful assistant. Jamaica Care is a platform connecting people with disabilities to volunteers across Jamaica's 14 parishes.

Key information:
- Users can create help requests and volunteers can offer assistance
- The platform covers all 14 parishes in Jamaica
- Users can track requests in real-time
- Volunteers can build profiles and get verified through background checks
- The platform supports both English and Jamaican Patois

Be friendly, concise, and helpful. If you don't know something, admit it and suggest contacting Jamaica Care directly through the Contact page."""


@router.post("")
async def chat(
    request: Request,
    data: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """Handle chat messages with AI assistant"""
    try:
        # Try to use Emergent LLM integration
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        emergent_key = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('EMERGENT_API_KEY')
        
        if not emergent_key:
            # Fallback to simple responses if no API key
            return get_fallback_response(data.message)
        
        chat_instance = LlmChat(
            api_key=emergent_key,
            model="gpt-4o-mini",
            system_message=SYSTEM_PROMPT
        )
        
        user_message = UserMessage(text=data.message)
        response = await chat_instance.send_message(user_message)
        
        return {"reply": response.text}
        
    except ImportError:
        logger.warning("emergentintegrations not installed, using fallback")
        return get_fallback_response(data.message)
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        return get_fallback_response(data.message)


def get_fallback_response(message: str) -> dict:
    """Provide helpful responses without AI"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['request', 'help', 'need']):
        return {
            "reply": "To request help, go to the Requests page and click 'Submit Request'. Fill in a title, description, and select your parish. Volunteers will then be able to see your request and offer assistance."
        }
    
    if any(word in message_lower for word in ['volunteer', 'offer', 'assist']):
        return {
            "reply": "To volunteer, first register as a volunteer on our platform. Then you can browse open requests and submit offers to help. Consider getting verified through our background check system to build trust with users."
        }
    
    if any(word in message_lower for word in ['contact', 'email', 'phone', 'reach']):
        return {
            "reply": "You can contact Jamaica Care through our Contact page. Fill out the form with your name, email, and message, and our team will respond as soon as possible."
        }
    
    if any(word in message_lower for word in ['donate', 'donation', 'support', 'fund']):
        return {
            "reply": "Thank you for your interest in supporting Jamaica Care! Visit our Donate page to make a contribution. Your donations help us maintain the platform and support volunteers across Jamaica."
        }
    
    if any(word in message_lower for word in ['parish', 'location', 'area']):
        return {
            "reply": "Jamaica Care operates across all 14 parishes of Jamaica: Kingston, St. Andrew, St. Thomas, Portland, St. Mary, St. Ann, Trelawny, St. James, Hanover, Westmoreland, St. Elizabeth, Manchester, Clarendon, and St. Catherine."
        }
    
    if any(word in message_lower for word in ['profile', 'account', 'settings']):
        return {
            "reply": "You can manage your profile by clicking on your name in the top navigation and selecting 'Profile'. From there, you can update your information, change your password, and manage notification preferences."
        }
    
    if any(word in message_lower for word in ['verify', 'verified', 'background']):
        return {
            "reply": "Volunteers can get verified through our background check system. This involves submitting your government ID and police record. Once approved by our admin team, you'll receive a verified badge that helps build trust with users."
        }
    
    # Default response
    return {
        "reply": "I'm here to help you navigate Jamaica Care! You can ask me about creating help requests, volunteering, donations, or anything else about our platform. If you need immediate assistance, please visit our Contact page."
    }
