"""
Chat routes - AI chatbot functionality with LLM integration
"""
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')
import uuid
import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(prefix="/api/chat", tags=["Chat"])
logger = logging.getLogger(__name__)

EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('EMERGENT_API_KEY')

# Cache the LLM chat instance for faster responses
_llm_instance = None


def get_llm_instance(session_id: str):
    """Get or create LLM instance with caching"""
    global _llm_instance
    
    if not EMERGENT_LLM_KEY:
        return None
    
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Create new instance for each session but reuse the import
        return LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message="You are Jamaica Care's friendly AI assistant. Help users with questions about the platform - creating help requests, volunteering, finding assistance, and general navigation. Be concise, supportive, and provide clear next steps. Keep responses under 3 sentences unless more detail is needed. If someone introduces themselves, greet them warmly by name."
        ).with_model("openai", "gpt-4o-mini")
    except ImportError:
        logger.warning("emergentintegrations not installed")
        return None
    except Exception as e:
        logger.error(f"Failed to create LLM instance: {e}")
        return None


@router.get("/warmup")
async def warmup():
    """Warm up the LLM connection to reduce first message latency"""
    if EMERGENT_LLM_KEY:
        try:
            # Just import and verify the module is available
            from emergentintegrations.llm.chat import LlmChat
            return {"status": "ready", "llm_available": True}
        except ImportError:
            return {"status": "ready", "llm_available": False, "reason": "module_not_installed"}
        except Exception as e:
            return {"status": "ready", "llm_available": False, "reason": str(e)}
    return {"status": "ready", "llm_available": False, "reason": "no_api_key"}


class ChatMessageSchema(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    messages: Optional[List[ChatMessageSchema]] = None


@router.post("")
async def chat(data: ChatRequest):
    """Handle chat messages with AI assistant using LLM"""
    session_id = data.session_id or str(uuid.uuid4())
    
    # Try LLM integration first
    llm_instance = get_llm_instance(session_id)
    if llm_instance:
        try:
            from emergentintegrations.llm.chat import UserMessage
            
            user_message = UserMessage(text=data.message)
            response = await llm_instance.send_message(user_message)
            
            return {"reply": response, "session_id": session_id}
            
        except Exception as e:
            logger.error(f"LLM chat error: {str(e)}")
    
    # Fallback responses if LLM not available
    return {"reply": get_fallback_response(data.message), "session_id": session_id}


def get_fallback_response(message: str) -> str:
    """Provide helpful responses without AI"""
    message_lower = message.lower()
    
    # Check for greetings with names
    if any(word in message_lower for word in ['hi', 'hello', 'hey']):
        # Try to extract name
        words = message.split()
        for i, word in enumerate(words):
            if word.lower() in ['am', "i'm", 'im', 'name', 'is', 'called']:
                if i + 1 < len(words):
                    name = words[i + 1].strip('.,!?')
                    return f"Hello {name}! Welcome to Jamaica Care. How can I assist you today? You can ask me about creating help requests, volunteering, or navigating the platform."
        return "Hello! Welcome to Jamaica Care. How can I assist you today?"
    
    if any(word in message_lower for word in ['request', 'help', 'need']):
        return "To request help, go to the Requests page and click 'Submit Request'. Fill in a title, description, and select your parish. Volunteers will then be able to see your request and offer assistance."
    
    if any(word in message_lower for word in ['volunteer', 'offer', 'assist']):
        return "To volunteer, first register as a volunteer on our platform. Then you can browse open requests and submit offers to help. Consider getting verified through our background check system to build trust with users."
    
    if any(word in message_lower for word in ['contact', 'email', 'phone', 'reach']):
        return "You can contact Jamaica Care through our Contact page. Fill out the form with your name, email, and message, and our team will respond as soon as possible."
    
    if any(word in message_lower for word in ['donate', 'donation', 'support', 'fund']):
        return "Thank you for your interest in supporting Jamaica Care! Visit our Donate page to make a contribution. Your donations help us maintain the platform and support volunteers across Jamaica."
    
    if any(word in message_lower for word in ['parish', 'location', 'area']):
        return "Jamaica Care operates across all 14 parishes of Jamaica: Kingston, St. Andrew, St. Thomas, Portland, St. Mary, St. Ann, Trelawny, St. James, Hanover, Westmoreland, St. Elizabeth, Manchester, Clarendon, and St. Catherine."
    
    if any(word in message_lower for word in ['profile', 'account', 'settings']):
        return "You can manage your profile by clicking on your name in the top navigation and selecting 'Profile'. From there, you can update your information, change your password, and manage notification preferences."
    
    if any(word in message_lower for word in ['verify', 'verified', 'background']):
        return "Volunteers can get verified through our background check system. This involves submitting your government ID and police record. Once approved by our admin team, you'll receive a verified badge that helps build trust with users."
    
    return "I'm here to help you navigate Jamaica Care! You can ask me about creating help requests, volunteering, donations, or anything else about our platform. If you need immediate assistance, please visit our Contact page."
