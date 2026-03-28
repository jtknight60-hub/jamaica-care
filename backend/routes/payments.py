"""
Payment routes - Stripe and PayPal integration
"""
import os
import httpx
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database import get_db
from models import User, Donation
from utils import get_current_user

router = APIRouter(prefix="/api/payments", tags=["Payments"])

# PayPal credentials
PAYPAL_CLIENT_ID = os.environ.get('PAYPAL_CLIENT_ID')
PAYPAL_SECRET = os.environ.get('PAYPAL_SECRET')
# PRODUCTION PayPal API (for real transactions)
PAYPAL_BASE_URL = "https://api-m.paypal.com"


class PaymentInitRequest(BaseModel):
    amount: float
    currency: str = "USD"
    provider: str  # stripe, paypal
    origin_url: Optional[str] = None
    donation_type: Optional[str] = "one_time"


class PayPalCaptureRequest(BaseModel):
    order_id: str


@router.get("/config")
async def get_payment_config():
    """Get payment configuration"""
    return {
        "providers": ["stripe", "paypal"],
        "currencies": ["USD", "JMD"],
        "stripe_publishable_key": os.environ.get('STRIPE_PUBLISHABLE_KEY', ''),
        "paypal_client_id": PAYPAL_CLIENT_ID or ''
    }


@router.post("/paypal/create-order")
async def paypal_create_order(
    data: PaymentInitRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create PayPal order"""
    if not PAYPAL_CLIENT_ID or not PAYPAL_SECRET:
        raise HTTPException(status_code=500, detail="PayPal not configured")
    
    try:
        async with httpx.AsyncClient() as client:
            # Get access token
            auth_response = await client.post(
                f"{PAYPAL_BASE_URL}/v1/oauth2/token",
                data={"grant_type": "client_credentials"},
                auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
            )
            
            if auth_response.status_code != 200:
                raise HTTPException(status_code=500, detail="PayPal authentication failed")
            
            access_token = auth_response.json()["access_token"]
            
            # Create order
            origin_url = data.origin_url or "https://jamaicacare.com"
            order_response = await client.post(
                f"{PAYPAL_BASE_URL}/v2/checkout/orders",
                json={
                    "intent": "CAPTURE",
                    "purchase_units": [{
                        "amount": {
                            "currency_code": data.currency,
                            "value": str(data.amount)
                        },
                        "description": f"Jamaica Care {data.donation_type} donation"
                    }],
                    "application_context": {
                        "return_url": f"{origin_url}/payment/success?provider=paypal",
                        "cancel_url": f"{origin_url}/payment/cancel"
                    }
                },
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if order_response.status_code not in [200, 201]:
                raise HTTPException(status_code=500, detail="Failed to create PayPal order")
            
            order_data = order_response.json()
            
            # Save donation record
            donation = Donation(
                user_id=current_user.id,
                amount=data.amount,
                currency=data.currency,
                payment_provider='paypal',
                payment_intent_id=order_data['id'],
                status='pending'
            )
            db.add(donation)
            await db.commit()
            
            return {
                "order_id": order_data['id'],
                "links": order_data.get('links', [])
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/paypal/capture/{order_id}")
async def paypal_capture_order(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Capture PayPal payment"""
    if not PAYPAL_CLIENT_ID or not PAYPAL_SECRET:
        raise HTTPException(status_code=500, detail="PayPal not configured")
    
    try:
        async with httpx.AsyncClient() as client:
            # Get access token
            auth_response = await client.post(
                f"{PAYPAL_BASE_URL}/v1/oauth2/token",
                data={"grant_type": "client_credentials"},
                auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
            )
            
            if auth_response.status_code != 200:
                raise HTTPException(status_code=500, detail="PayPal authentication failed")
            
            access_token = auth_response.json()["access_token"]
            
            # Capture payment
            capture_response = await client.post(
                f"{PAYPAL_BASE_URL}/v2/checkout/orders/{order_id}/capture",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json"
                }
            )
            
            if capture_response.status_code not in [200, 201]:
                raise HTTPException(status_code=500, detail="Failed to capture PayPal payment")
            
            capture_data = capture_response.json()
            
            # Update donation record
            result = await db.execute(
                select(Donation).where(Donation.payment_intent_id == order_id)
            )
            donation = result.scalar_one_or_none()
            
            if donation:
                donation.status = 'completed' if capture_data['status'] == 'COMPLETED' else 'failed'
                await db.commit()
            
            return {
                "success": capture_data['status'] == 'COMPLETED',
                "status": capture_data['status']
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
