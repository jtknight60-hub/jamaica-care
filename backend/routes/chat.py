"""
Chat routes - AI chatbot functionality with LLM integration
"""
import os
import uuid
import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database import get_db
from models import ChatMessage

router = APIRouter(prefix="/api/chat", tags=["Chat"])
logger = logging.getLogger(__name__)

EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY') or os.environ.get('EMERGENT_API_KEY')


class ChatMessageSchema(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    messages: Optional[List[ChatMessageSchema]] = None


@router.post("")
async def chat(data: ChatRequest, db: AsyncSession = Depends(get_db)):
    """Handle chat messages with AI assistant using LLM"""
    session_id = data.session_id or str(uuid.uuid4())
    
    # Try LLM integration first
    if EMERGENT_LLM_KEY:
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            
            chat_instance = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=session_id,
                system_message="You are Jamaica Care's friendly AI assistant. Help users with questions about the platform - creating help requests, volunteering, finding assistance, and general navigation. Be concise, supportive, and provide clear next steps. Keep responses under 3 sentences unless more detail is needed. If someone introduces themselves, greet them warmly by name."
            ).with_model("openai", "gpt-4o-mini")
            
            user_message = UserMessage(text=data.message)
            response = await chat_instance.send_message(user_message)
            
            # Store messages in database
            chat_msg = ChatMessage(
                session_id=session_id,
                role='user',
                content=data.message
            )
            db.add(chat_msg)
            
            assistant_msg = ChatMessage(
                session_id=session_id,
                role='assistant',
                content=response
            )
            db.add(assistant_msg)
            await db.commit()
            
            return {"reply": response, "session_id": session_id}
            
        except ImportError:
            logger.warning("emergentintegrations not installed, using fallback")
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
