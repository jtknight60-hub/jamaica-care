"""
Review routes - user and volunteer reviews
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, Review
from schemas import ReviewCreate
from utils import get_current_user

router = APIRouter(prefix="/api/reviews", tags=["Reviews"])


@router.post("")
async def create_review(
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a review for another user"""
    # Can't review yourself
    if data.reviewee_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot review yourself")
    
    # Check if reviewee exists
    reviewee_result = await db.execute(select(User).where(User.id == data.reviewee_id))
    reviewee = reviewee_result.scalar_one_or_none()
    
    if not reviewee:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate rating
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    review = Review(
        reviewer_id=current_user.id,
        reviewee_id=data.reviewee_id,
        request_id=data.request_id,
        rating=data.rating,
        comment=data.comment
    )
    
    db.add(review)
    await db.commit()
    await db.refresh(review)
    
    return {
        "id": review.id,
        "rating": review.rating,
        "comment": review.comment,
        "created_at": review.created_at.isoformat() if review.created_at else None
    }


@router.get("/user/{user_id}")
async def get_user_reviews(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get all reviews for a user"""
    # Get reviews received
    received_result = await db.execute(
        select(Review).where(Review.reviewee_id == user_id).order_by(Review.created_at.desc())
    )
    received = received_result.scalars().all()
    
    # Get reviews given
    given_result = await db.execute(
        select(Review).where(Review.reviewer_id == user_id)
    )
    given = given_result.scalars().all()
    
    # Calculate average rating
    if received:
        avg_rating = sum(r.rating for r in received) / len(received)
    else:
        avg_rating = 0
    
    # Get reviewer names
    received_list = []
    for review in received:
        reviewer_result = await db.execute(select(User).where(User.id == review.reviewer_id))
        reviewer = reviewer_result.scalar_one_or_none()
        received_list.append({
            "id": review.id,
            "rating": review.rating,
            "comment": review.comment,
            "reviewer_name": reviewer.name if reviewer else "Anonymous",
            "reviewer_avatar": reviewer.avatar_url if reviewer else None,
            "created_at": review.created_at.isoformat() if review.created_at else None
        })
    
    return {
        "received": received_list,
        "given_count": len(given),
        "total_received": len(received),
        "average_rating": round(avg_rating, 1)
    }


@router.get("/my")
async def get_my_reviews(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get reviews for current user"""
    return await get_user_reviews(current_user.id, db)


@router.delete("/{review_id}")
async def delete_review(
    review_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a review (only by reviewer or admin)"""
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    if review.reviewer_id != current_user.id and current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.delete(review)
    await db.commit()
    
    return {"success": True}
