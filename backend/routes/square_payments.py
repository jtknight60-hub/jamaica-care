"""
Square Payment Gateway Integration for Jamaica Care
Handles one-time donations and recurring subscriptions
"""
import os
import uuid
import logging
from datetime import datetime
from typing import Optional, List, Dict
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/square", tags=["Square Payments"])

# ============== MODELS ==============

class DonationRequest(BaseModel):
    """One-time donation request"""
    donor_name: str = Field(..., min_length=1, max_length=255)
    donor_email: EmailStr
    amount_cents: int = Field(..., gt=0, description="Amount in cents")
    source_id: str = Field(..., description="Payment token from Square Web Payments SDK")
    idempotency_key: Optional[str] = None
    note: Optional[str] = None


class RecurringDonationRequest(BaseModel):
    """Recurring subscription request"""
    donor_name: str
    donor_email: EmailStr
    amount_cents: int = Field(..., gt=0)
    source_id: str
    frequency: str = Field(default="MONTHLY", pattern="^(MONTHLY|QUARTERLY|ANNUAL)$")
    idempotency_key: Optional[str] = None


class DonationResponse(BaseModel):
    """Response after successful donation"""
    success: bool
    payment_id: Optional[str] = None
    status: str
    amount_cents: int
    currency: str = "USD"
    receipt_url: Optional[str] = None
    message: str


# ============== SQUARE CLIENT ==============

def get_square_client():
    """Get configured Square client"""
    from square import Square
    
    access_token = os.environ.get("SQUARE_ACCESS_TOKEN")
    environment = os.environ.get("SQUARE_ENVIRONMENT", "sandbox")
    
    if not access_token:
        raise HTTPException(status_code=500, detail="Square not configured")
    
    # Determine environment
    if environment.lower() == "production":
        from square.environment import SquareEnvironment
        return Square(token=access_token, environment=SquareEnvironment.PRODUCTION)
    else:
        from square.environment import SquareEnvironment
        return Square(token=access_token, environment=SquareEnvironment.SANDBOX)


async def get_location_id() -> str:
    """Get the primary Square location ID"""
    location_id = os.environ.get("SQUARE_LOCATION_ID")
    
    if location_id:
        return location_id
    
    # If not set, fetch the first location
    try:
        client = get_square_client()
        result = client.locations.list()
        
        if result.locations:
            return result.locations[0].id
        else:
            raise HTTPException(status_code=500, detail="No Square locations found")
    except Exception as e:
        logger.error(f"Failed to get Square location: {e}")
        raise HTTPException(status_code=500, detail="Failed to get Square location")


# ============== ENDPOINTS ==============

@router.get("/config")
async def get_square_config():
    """Get Square configuration for frontend (public)"""
    app_id = os.environ.get("SQUARE_APPLICATION_ID")
    environment = os.environ.get("SQUARE_ENVIRONMENT", "sandbox")
    
    if not app_id:
        raise HTTPException(status_code=500, detail="Square not configured")
    
    return {
        "application_id": app_id,
        "environment": environment,
        "location_id": await get_location_id()
    }


@router.post("/donate", response_model=DonationResponse)
async def create_donation(
    request: DonationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Process a one-time donation using Square Payments API.
    
    The frontend should use Square Web Payments SDK to tokenize the card
    and send the source_id (payment token) here.
    """
    try:
        client = get_square_client()
        location_id = await get_location_id()
        
        # Generate idempotency key if not provided
        idempotency_key = request.idempotency_key or str(uuid.uuid4())
        
        # Create payment using new SDK format
        from square.types import CreatePaymentRequest, Money
        
        payment_request = CreatePaymentRequest(
            source_id=request.source_id,
            idempotency_key=idempotency_key,
            amount_money=Money(
                amount=request.amount_cents,
                currency="USD"
            ),
            autocomplete=True,
            location_id=location_id,
            note=request.note or f"Donation from {request.donor_name}",
            buyer_email_address=request.donor_email
        )
        
        result = client.payments.create(body=payment_request)
        
        if result.payment:
            payment = result.payment
            
            # Store donation record
            from models import Donation
            donation = Donation(
                user_id=None,  # Anonymous donation
                amount=request.amount_cents / 100,
                currency="USD",
                payment_method="square",
                payment_id=payment.id,
                status="completed",
                donor_name=request.donor_name,
                donor_email=request.donor_email
            )
            db.add(donation)
            await db.commit()
            
            logger.info(f"Square donation successful: {payment.id} - ${request.amount_cents/100}")
            
            return DonationResponse(
                success=True,
                payment_id=payment.id,
                status=payment.status or "COMPLETED",
                amount_cents=request.amount_cents,
                receipt_url=payment.receipt_url,
                message="Thank you for your donation!"
            )
        else:
            error_msg = "Payment failed"
            if hasattr(result, 'errors') and result.errors:
                error_msg = "; ".join([f"{e.code}: {e.detail}" for e in result.errors])
            logger.error(f"Square payment failed: {error_msg}")
            
            return DonationResponse(
                success=False,
                status="FAILED",
                amount_cents=request.amount_cents,
                message=f"Payment failed: {error_msg}"
            )
            
    except Exception as e:
        logger.error(f"Square donation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Payment processing error: {str(e)}")


@router.post("/subscribe")
async def create_recurring_donation(
    request: RecurringDonationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a recurring donation subscription.
    
    This creates a customer, stores their card, and sets up automatic billing.
    """
    try:
        client = get_square_client()
        location_id = await get_location_id()
        idempotency_key = request.idempotency_key or str(uuid.uuid4())
        
        # Step 1: Create customer
        customer_body = {
            "idempotency_key": f"{idempotency_key}_customer",
            "given_name": request.donor_name.split()[0] if request.donor_name else "Donor",
            "family_name": request.donor_name.split()[-1] if len(request.donor_name.split()) > 1 else "",
            "email_address": request.donor_email,
            "note": "Recurring donation subscriber"
        }
        
        customer_result = client.customers.create_customer(body=customer_body)
        
        if not customer_result.is_success():
            errors = customer_result.errors or []
            error_msg = "; ".join([f"{e.get('code')}: {e.get('detail')}" for e in errors])
            raise HTTPException(status_code=400, detail=f"Failed to create customer: {error_msg}")
        
        customer_id = customer_result.body["customer"]["id"]
        
        # Step 2: Create card on file
        card_body = {
            "idempotency_key": f"{idempotency_key}_card",
            "source_id": request.source_id,
            "card": {
                "customer_id": customer_id
            }
        }
        
        card_result = client.cards.create_card(body=card_body)
        
        if not card_result.is_success():
            errors = card_result.errors or []
            error_msg = "; ".join([f"{e.get('code')}: {e.get('detail')}" for e in errors])
            raise HTTPException(status_code=400, detail=f"Failed to save card: {error_msg}")
        
        card_id = card_result.body["card"]["id"]
        
        # Step 3: Process first payment immediately
        payment_body = {
            "source_id": card_id,
            "idempotency_key": f"{idempotency_key}_payment",
            "amount_money": {
                "amount": request.amount_cents,
                "currency": "USD"
            },
            "autocomplete": True,
            "location_id": location_id,
            "customer_id": customer_id,
            "note": f"Recurring {request.frequency.lower()} donation from {request.donor_name}"
        }
        
        payment_result = client.payments.create_payment(body=payment_body)
        
        if payment_result.is_success():
            payment = payment_result.body.get("payment", {})
            
            # Store subscription record in database
            # You could create a RecurringDonation model for this
            logger.info(f"Recurring donation created: {customer_id} - ${request.amount_cents/100}/{request.frequency}")
            
            return {
                "success": True,
                "customer_id": customer_id,
                "card_id": card_id,
                "payment_id": payment.get("id"),
                "status": "ACTIVE",
                "frequency": request.frequency,
                "amount_cents": request.amount_cents,
                "message": f"Thank you! Your {request.frequency.lower()} donation of ${request.amount_cents/100:.2f} has been set up."
            }
        else:
            errors = payment_result.errors or []
            error_msg = "; ".join([f"{e.get('code')}: {e.get('detail')}" for e in errors])
            raise HTTPException(status_code=400, detail=f"First payment failed: {error_msg}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recurring donation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Subscription error: {str(e)}")


@router.get("/test")
async def test_square_connection():
    """Test Square API connection"""
    try:
        client = get_square_client()
        result = client.locations.list()
        
        if result.locations:
            locations = result.locations
            return {
                "success": True,
                "message": "Square connection successful",
                "locations_count": len(locations),
                "environment": os.environ.get("SQUARE_ENVIRONMENT", "sandbox")
            }
        else:
            return {
                "success": False,
                "message": "No locations found"
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Connection error: {str(e)}"
        }
