"""
Payment routes - Stripe and PayPal integration
"""
import os
import httpx
import logging
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

# Try to load .env file if it exists (for local development)
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

from database import get_db
from models import User, Donation
from utils import get_current_user, get_optional_user

router = APIRouter(prefix="/api/payments", tags=["Payments"])
logger = logging.getLogger(__name__)

# PRODUCTION PayPal API (for real transactions)
PAYPAL_BASE_URL = "https://api-m.paypal.com"


def get_paypal_credentials():
    """Get PayPal credentials at runtime"""
    client_id = os.environ.get('PAYPAL_CLIENT_ID')
    secret = os.environ.get('PAYPAL_SECRET')
    
    if not client_id or not secret:
        logger.error(f"PayPal credentials missing! CLIENT_ID exists: {bool(client_id)}, SECRET exists: {bool(secret)}")
        logger.error(f"Available env vars: {[k for k in os.environ.keys() if 'PAYPAL' in k.upper()]}")
    
    return client_id, secret


class PaymentInitRequest(BaseModel):
    amount: float
    currency: str = "USD"
    provider: str  # stripe, paypal
    origin_url: Optional[str] = None
    donation_type: Optional[str] = "one_time"


class DonationRequest(BaseModel):
    amount: float
    donor_name: Optional[str] = None
    donor_email: Optional[str] = None
    message: Optional[str] = None
    is_anonymous: bool = False
    provider: str  # wipay, paypal
    origin_url: Optional[str] = None
    currency: str = "USD"


class PayPalCaptureRequest(BaseModel):
    order_id: str


class PremiumSubscriptionRequest(BaseModel):
    plan_id: str  # premium_monthly, premium_yearly
    origin_url: Optional[str] = None


# Premium plan definitions
PREMIUM_PLANS = {
    "premium_monthly": {
        "name": "Premium Monthly",
        "amount": 75.00,
        "currency": "USD",
        "period": "month"
    },
    "premium_yearly": {
        "name": "Premium Yearly",
        "amount": 750.00,
        "currency": "USD",
        "period": "year"
    }
}


@router.get("/plans")
async def get_premium_plans():
    """Get available premium subscription plans"""
    return {
        "plans": PREMIUM_PLANS,
        "transaction_fee_percent": 5
    }


@router.post("/subscribe")
async def create_premium_subscription(
    data: PremiumSubscriptionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create PayPal subscription order for premium plan"""
    if data.plan_id not in PREMIUM_PLANS:
        raise HTTPException(status_code=400, detail=f"Invalid plan: {data.plan_id}")
    
    plan = PREMIUM_PLANS[data.plan_id]
    PAYPAL_CLIENT_ID, PAYPAL_SECRET = get_paypal_credentials()
    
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
            origin_url = data.origin_url or "https://jamaica-care.com"
            order_response = await client.post(
                f"{PAYPAL_BASE_URL}/v2/checkout/orders",
                json={
                    "intent": "CAPTURE",
                    "purchase_units": [{
                        "amount": {
                            "currency_code": plan["currency"],
                            "value": str(plan["amount"])
                        },
                        "description": f"Jamaica Care {plan['name']} Subscription"
                    }],
                    "application_context": {
                        "return_url": f"{origin_url}/payment/success?provider=paypal&plan={data.plan_id}",
                        "cancel_url": f"{origin_url}/payment/cancel"
                    }
                },
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            if order_response.status_code not in [200, 201]:
                logger.error(f"PayPal order creation failed: {order_response.text}")
                raise HTTPException(status_code=500, detail="Failed to create PayPal order")
            
            order_data = order_response.json()
            
            # Find approval URL
            approval_url = None
            for link in order_data.get("links", []):
                if link["rel"] == "approve":
                    approval_url = link["href"]
                    break
            
            return {
                "order_id": order_data["id"],
                "approval_url": approval_url,
                "plan": plan
            }
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Premium subscription error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
async def get_payment_config():
    """Get payment configuration"""
    client_id, _ = get_paypal_credentials()
    return {
        "providers": ["paypal", "wipay"],
        "currencies": ["USD", "JMD"],
        "paypal_client_id": client_id or ''
    }


@router.get("/debug-env")
async def debug_env():
    """Debug endpoint to check environment variables - REMOVE IN PRODUCTION"""
    import os
    client_id = os.environ.get('PAYPAL_CLIENT_ID', '')
    secret = os.environ.get('PAYPAL_SECRET', '')
    
    # Get all env var names that contain PAYPAL (for debugging)
    paypal_vars = [k for k in os.environ.keys() if 'PAYPAL' in k.upper() or 'PAY' in k.upper()]
    
    return {
        "paypal_client_id_exists": bool(client_id),
        "paypal_client_id_length": len(client_id) if client_id else 0,
        "paypal_client_id_preview": client_id[:10] + "..." if client_id and len(client_id) > 10 else "MISSING",
        "paypal_secret_exists": bool(secret),
        "paypal_secret_length": len(secret) if secret else 0,
        "paypal_related_env_vars": paypal_vars,
        "total_env_vars": len(os.environ)
    }


@router.post("/donate")
async def create_donation(
    data: DonationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_optional_user)
):
    """Create a donation via PayPal or WiPay"""
    logger.info(f"Creating donation: {data.amount} {data.currency} via {data.provider}")
    
    if data.provider == 'paypal':
        # Get credentials at runtime
        PAYPAL_CLIENT_ID, PAYPAL_SECRET = get_paypal_credentials()
        
        if not PAYPAL_CLIENT_ID or not PAYPAL_SECRET:
            raise HTTPException(status_code=500, detail="PayPal not configured. Please contact support.")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Get PayPal access token
                logger.info("Getting PayPal access token...")
                auth_response = await client.post(
                    f"{PAYPAL_BASE_URL}/v1/oauth2/token",
                    data={"grant_type": "client_credentials"},
                    auth=(PAYPAL_CLIENT_ID, PAYPAL_SECRET)
                )
                
                if auth_response.status_code != 200:
                    logger.error(f"PayPal auth failed: {auth_response.status_code} - {auth_response.text}")
                    raise HTTPException(status_code=500, detail="PayPal authentication failed")
                
                access_token = auth_response.json()["access_token"]
                logger.info("PayPal access token obtained")
                
                # Create PayPal order
                origin_url = data.origin_url or "https://jamaica-care.com"
                description = f"Donation to Jamaica Care"
                if data.donor_name and not data.is_anonymous:
                    description = f"Donation from {data.donor_name}"
                
                order_payload = {
                    "intent": "CAPTURE",
                    "purchase_units": [{
                        "amount": {
                            "currency_code": data.currency,
                            "value": f"{data.amount:.2f}"
                        },
                        "description": description
                    }],
                    "application_context": {
                        "brand_name": "Jamaica Care",
                        "landing_page": "BILLING",
                        "user_action": "PAY_NOW",
                        "return_url": f"{origin_url}/payment/success?provider=paypal",
                        "cancel_url": f"{origin_url}/donate"
                    }
                }
                
                logger.info(f"Creating PayPal order: {order_payload}")
                order_response = await client.post(
                    f"{PAYPAL_BASE_URL}/v2/checkout/orders",
                    json=order_payload,
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    }
                )
                
                if order_response.status_code not in [200, 201]:
                    logger.error(f"PayPal order failed: {order_response.status_code} - {order_response.text}")
                    raise HTTPException(status_code=500, detail=f"Failed to create PayPal order: {order_response.text}")
                
                order_data = order_response.json()
                logger.info(f"PayPal order created: {order_data['id']}")
                
                # Save donation record
                donation = Donation(
                    user_id=current_user.id if current_user else None,
                    donor_name=data.donor_name if not data.is_anonymous else "Anonymous",
                    donor_email=data.donor_email,
                    amount=data.amount,
                    currency=data.currency,
                    message=data.message,
                    is_anonymous=data.is_anonymous,
                    payment_provider='paypal',
                    payment_intent_id=order_data['id'],
                    status='pending'
                )
                db.add(donation)
                await db.commit()
                
                # Find the approval URL
                approval_url = None
                for link in order_data.get('links', []):
                    if link.get('rel') == 'approve':
                        approval_url = link.get('href')
                        break
                
                if not approval_url:
                    raise HTTPException(status_code=500, detail="No approval URL from PayPal")
                
                return {
                    "order_id": order_data['id'],
                    "approval_url": approval_url
                }
                
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"PayPal donation error: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Payment processing error: {str(e)}")
    
    elif data.provider == 'wipay':
        # WiPay is not configured yet
        raise HTTPException(status_code=501, detail="WiPay integration coming soon. Please use PayPal.")
    
    else:
        raise HTTPException(status_code=400, detail=f"Unknown payment provider: {data.provider}")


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
