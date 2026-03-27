"""
Community routes - Stories, blog, community features
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database import get_db
from models import User, CommunityStory
from utils import get_current_user, get_optional_user

router = APIRouter(prefix="/api/community", tags=["Community"])


class StoryCreate(BaseModel):
    title: str
    content: str
    category: Optional[str] = None


@router.get("/stories")
async def get_stories(
    db: AsyncSession = Depends(get_db)
):
    """Get all approved community stories"""
    result = await db.execute(
        select(CommunityStory)
        .where(CommunityStory.is_approved.is_(True))
        .order_by(CommunityStory.created_at.desc())
        .limit(20)
    )
    stories = result.scalars().all()
    
    return {
        "stories": [
            {
                "id": s.id,
                "title": s.title,
                "content": s.content,
                "category": s.category,
                "author_name": s.author_name,
                "author_id": s.author_id,
                "created_at": s.created_at.isoformat() if s.created_at else None
            }
            for s in stories
        ]
    }


@router.post("/stories")
async def create_story(
    data: StoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Submit a new community story"""
    story = CommunityStory(
        title=data.title,
        content=data.content,
        category=data.category or "general",
        author_id=current_user.id,
        author_name=current_user.name,
        is_approved=True  # Auto-approve for now
    )
    
    db.add(story)
    await db.commit()
    await db.refresh(story)
    
    return {
        "id": story.id,
        "title": story.title,
        "content": story.content,
        "category": story.category,
        "author_name": story.author_name,
        "author_id": story.author_id,
        "created_at": story.created_at.isoformat() if story.created_at else None
    }


@router.delete("/stories/{story_id}")
async def delete_story(
    story_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a community story (owner or admin only)"""
    result = await db.execute(select(CommunityStory).where(CommunityStory.id == story_id))
    story = result.scalar_one_or_none()
    
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    
    if story.author_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.delete(story)
    await db.commit()
    
    return {"success": True}
