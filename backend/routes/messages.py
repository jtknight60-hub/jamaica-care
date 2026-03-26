"""
Messaging routes - In-app messaging between users
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Conversation, Message
from schemas import MessageCreate
from utils import get_current_user
from email_service import send_new_message_notification

router = APIRouter(prefix="/api/messages", tags=["Messaging"])


@router.post("")
async def send_message(
    data: MessageCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a message to another user"""
    # Find or create conversation
    result = await db.execute(
        select(Conversation).where(
            or_(
                and_(Conversation.participant_1_id == current_user.id, Conversation.participant_2_id == data.recipient_id),
                and_(Conversation.participant_1_id == data.recipient_id, Conversation.participant_2_id == current_user.id)
            )
        )
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        conversation = Conversation(
            participant_1_id=current_user.id,
            participant_2_id=data.recipient_id,
            request_id=data.request_id
        )
        db.add(conversation)
        await db.flush()
    
    # Create message
    message = Message(
        conversation_id=conversation.id,
        sender_id=current_user.id,
        content=data.content
    )
    db.add(message)
    
    # Update conversation timestamp
    conversation.last_message_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(message)
    
    # Get recipient for notification
    recipient_result = await db.execute(select(User).where(User.id == data.recipient_id))
    recipient = recipient_result.scalar_one_or_none()
    
    if recipient and recipient.email:
        background_tasks.add_task(
            send_new_message_notification,
            recipient.email,
            recipient.name,
            current_user.name,
            data.content,
            conversation.id
        )
    
    return {
        "id": message.id,
        "conversation_id": conversation.id,
        "content": message.content,
        "created_at": message.created_at.isoformat()
    }


@router.get("/conversations")
async def get_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all conversations for current user"""
    result = await db.execute(
        select(Conversation).where(
            or_(
                Conversation.participant_1_id == current_user.id,
                Conversation.participant_2_id == current_user.id
            )
        ).order_by(Conversation.last_message_at.desc())
    )
    conversations = result.scalars().all()
    
    conversation_list = []
    for conv in conversations:
        # Get the other participant
        other_id = conv.participant_2_id if conv.participant_1_id == current_user.id else conv.participant_1_id
        other_result = await db.execute(select(User).where(User.id == other_id))
        other_user = other_result.scalar_one_or_none()
        
        # Get unread count
        unread_result = await db.execute(
            select(Message).where(
                Message.conversation_id == conv.id,
                Message.sender_id != current_user.id,
                Message.is_read == False
            )
        )
        unread_count = len(unread_result.scalars().all())
        
        # Get last message
        last_msg_result = await db.execute(
            select(Message).where(Message.conversation_id == conv.id).order_by(Message.created_at.desc()).limit(1)
        )
        last_message = last_msg_result.scalar_one_or_none()
        
        conversation_list.append({
            "id": conv.id,
            "other_user": {
                "id": other_user.id if other_user else None,
                "name": other_user.name if other_user else "Unknown",
                "avatar_url": other_user.avatar_url if other_user else None
            },
            "last_message": last_message.content[:50] + "..." if last_message and len(last_message.content) > 50 else (last_message.content if last_message else None),
            "last_message_at": conv.last_message_at.isoformat() if conv.last_message_at else None,
            "unread_count": unread_count
        })
    
    return {"conversations": conversation_list}


@router.get("/conversation/{conversation_id}")
async def get_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all messages in a conversation"""
    # Verify user is participant
    conv_result = await db.execute(
        select(Conversation).where(
            Conversation.id == conversation_id,
            or_(
                Conversation.participant_1_id == current_user.id,
                Conversation.participant_2_id == current_user.id
            )
        )
    )
    conversation = conv_result.scalar_one_or_none()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get messages
    messages_result = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
    )
    messages = messages_result.scalars().all()
    
    # Mark messages as read
    for msg in messages:
        if msg.sender_id != current_user.id and not msg.is_read:
            msg.is_read = True
    await db.commit()
    
    return {
        "messages": [
            {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "content": msg.content,
                "is_read": msg.is_read,
                "created_at": msg.created_at.isoformat(),
                "is_mine": msg.sender_id == current_user.id
            }
            for msg in messages
        ]
    }
