"""
Email service module for Jamaica Care using SendGrid
Handles welcome emails, password reset, and help request notifications
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from typing import Optional

# Load environment variables (do not override K8s env vars in production)
load_dotenv(Path(__file__).parent / '.env', override=False)

SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
SENDER_EMAIL = os.environ.get('SENDGRID_SENDER_EMAIL', 'noreply@jamaica-care.com')
SENDER_NAME = "Jamaica Care"

class EmailDeliveryError(Exception):
    pass

def send_email(to_email: str, subject: str, html_content: str, plain_content: Optional[str] = None) -> bool:
    """
    Send an email via SendGrid
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        html_content: HTML content of the email
        plain_content: Optional plain text content
        
    Returns:
        True if email was sent successfully
        
    Raises:
        EmailDeliveryError if sending fails
    """
    if not SENDGRID_API_KEY:
        print("WARNING: SendGrid API key not configured. Email not sent.")
        return False
    
    message = Mail(
        from_email=Email(SENDER_EMAIL, SENDER_NAME),
        to_emails=To(to_email),
        subject=subject,
        html_content=Content("text/html", html_content)
    )
    
    if plain_content:
        message.add_content(Content("text/plain", plain_content))
    
    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        return response.status_code in [200, 201, 202]
    except Exception as e:
        print(f"SendGrid error: {str(e)}")
        raise EmailDeliveryError(f"Failed to send email: {str(e)}")


def send_welcome_email(user_email: str, user_name: str) -> bool:
    """Send welcome email to newly registered users"""
    subject = "Welcome to Jamaica Care! 🇯🇲"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #009b3a 0%, #fed100 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #009b3a; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .feature {{ padding: 10px; margin: 10px 0; background: #f9f9f9; border-left: 4px solid #009b3a; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🇯🇲 Welcome to Jamaica Care!</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name}!</h2>
                <p>Thank you for joining Jamaica Care - Jamaica's community platform connecting people with disabilities to support and volunteers across all 14 parishes.</p>
                
                <div class="feature">
                    <strong>🤝 Request Help</strong>
                    <p>Post requests for assistance and connect with caring volunteers in your parish.</p>
                </div>
                
                <div class="feature">
                    <strong>💪 Become a Volunteer</strong>
                    <p>Make a difference in your community by helping those in need.</p>
                </div>
                
                <div class="feature">
                    <strong>🗺️ Live Map</strong>
                    <p>See real-time activity across Jamaica's parishes.</p>
                </div>
                
                <p style="text-align: center;">
                    <a href="https://jamaicacare.com/user-dashboard" class="button">Get Started</a>
                </p>
                
                <p>If you have any questions, please don't hesitate to contact us.</p>
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
                <p>Emergency? Call 119 (Police/Fire/Ambulance) or 110 (Police)</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_password_reset_email(user_email: str, user_name: str, reset_token: str, frontend_url: str = "https://jamaicacare.com") -> bool:
    """Send password reset email with reset link"""
    subject = "Reset Your Jamaica Care Password"
    reset_link = f"{frontend_url}/reset-password/{reset_token}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #009b3a 0%, #fed100 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #009b3a; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .warning {{ background: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔐 Password Reset</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name},</h2>
                <p>We received a request to reset your Jamaica Care password. Click the button below to create a new password:</p>
                
                <p style="text-align: center;">
                    <a href="{reset_link}" class="button">Reset Password</a>
                </p>
                
                <div class="warning">
                    <strong>⚠️ Important:</strong>
                    <ul>
                        <li>This link will expire in 1 hour</li>
                        <li>If you didn't request this reset, please ignore this email</li>
                        <li>Your password won't change until you create a new one</li>
                    </ul>
                </div>
                
                <p>If the button doesn't work, copy and paste this link into your browser:</p>
                <p style="word-break: break-all; background: #f5f5f5; padding: 10px; border-radius: 5px; font-size: 12px;">{reset_link}</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_help_request_notification(
    volunteer_email: str,
    volunteer_name: str,
    request_title: str,
    request_description: str,
    request_parish: str,
    requester_name: str,
    request_id: str,
    frontend_url: str = "https://jamaicacare.com"
) -> bool:
    """Send notification to volunteers about new help requests in their parish"""
    subject = f"New Help Request in {request_parish.replace('_', ' ').title()}"
    request_link = f"{frontend_url}/request-details/{request_id}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #009b3a 0%, #fed100 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #009b3a; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .request-card {{ background: #f9f9f9; border: 1px solid #e0e0e0; padding: 20px; border-radius: 10px; margin: 20px 0; }}
            .request-card h3 {{ color: #009b3a; margin-top: 0; }}
            .badge {{ display: inline-block; background: #009b3a; color: white; padding: 5px 15px; border-radius: 15px; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🆘 New Help Request</h1>
            </div>
            <div class="content">
                <h2>Hello {volunteer_name}!</h2>
                <p>Someone in your area needs help! A new help request has been posted in <strong>{request_parish.replace('_', ' ').title()}</strong>.</p>
                
                <div class="request-card">
                    <span class="badge">📍 {request_parish.replace('_', ' ').title()}</span>
                    <h3>{request_title}</h3>
                    <p>{request_description[:200]}{'...' if len(request_description) > 200 else ''}</p>
                    <p><strong>Posted by:</strong> {requester_name}</p>
                </div>
                
                <p style="text-align: center;">
                    <a href="{request_link}" class="button">View Request & Offer Help</a>
                </p>
                
                <p>Your help can make a real difference in someone's life today!</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
                <p>You received this because you're a volunteer in {request_parish.replace('_', ' ').title()}</p>
                <p><a href="{frontend_url}/profile">Manage notification preferences</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(volunteer_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_offer_notification(
    user_email: str,
    user_name: str,
    request_title: str,
    volunteer_name: str,
    offer_message: str,
    request_id: str,
    frontend_url: str = "https://jamaicacare.com"
) -> bool:
    """Notify user when a volunteer offers to help their request"""
    subject = f"Good News! Someone Wants to Help - {request_title}"
    request_link = f"{frontend_url}/request-details/{request_id}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #009b3a 0%, #fed100 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #009b3a; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .offer-card {{ background: #e8f5e9; border: 1px solid #4caf50; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 Good News!</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name}!</h2>
                <p>Great news! A volunteer has offered to help with your request:</p>
                
                <div class="offer-card">
                    <p><strong>Your Request:</strong> {request_title}</p>
                    <p><strong>Volunteer:</strong> {volunteer_name}</p>
                    {f'<p><strong>Message:</strong> "{offer_message}"</p>' if offer_message else ''}
                </div>
                
                <p style="text-align: center;">
                    <a href="{request_link}" class="button">View Offer & Respond</a>
                </p>
                
                <p>Please review the offer and accept or decline based on your needs.</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False



def send_email_verification(user_email: str, user_name: str, verification_token: str, frontend_url: str = "https://jamaica-care.com") -> bool:
    """Send email verification link to new users"""
    subject = "Verify Your Jamaica Care Account"
    verification_link = f"{frontend_url}/verify-email/{verification_token}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #009b3a 0%, #fed100 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #009b3a; color: white; padding: 14px 35px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; font-size: 16px; }}
            .button:hover {{ background: #007a2e; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .warning {{ background: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin: 15px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🇯🇲 Verify Your Email</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name}!</h2>
                <p>Thank you for registering with Jamaica Care. To complete your registration and start using our platform, please verify your email address by clicking the button below:</p>
                
                <p style="text-align: center;">
                    <a href="{verification_link}" class="button">Verify My Email</a>
                </p>
                
                <div class="warning">
                    <strong>⚠️ Important:</strong>
                    <ul>
                        <li>This verification link will expire in 24 hours</li>
                        <li>If you didn't create an account, please ignore this email</li>
                        <li>You won't be able to access all features until your email is verified</li>
                    </ul>
                </div>
                
                <p>If the button doesn't work, copy and paste this link into your browser:</p>
                <p style="word-break: break-all; background: #f5f5f5; padding: 10px; border-radius: 5px; font-size: 12px;">{verification_link}</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
                <p>Emergency? Call 119 (Police/Fire/Ambulance) or 110 (Police)</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_new_message_notification(
    recipient_email: str,
    recipient_name: str,
    sender_name: str,
    message_preview: str,
    conversation_id: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send notification when user receives a new message"""
    subject = f"New Message from {sender_name}"
    message_link = f"{frontend_url}/messages/{conversation_id}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .message-preview {{ background: #f0f9ff; border-left: 4px solid #3b82f6; padding: 15px; margin: 15px 0; border-radius: 0 8px 8px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>💬 New Message</h1>
            </div>
            <div class="content">
                <h2>Hello {recipient_name}!</h2>
                <p>You have received a new message from <strong>{sender_name}</strong>:</p>
                
                <div class="message-preview">
                    <p style="margin: 0; font-style: italic;">"{message_preview[:200]}{'...' if len(message_preview) > 200 else ''}"</p>
                </div>
                
                <p style="text-align: center;">
                    <a href="{message_link}" class="button">View Conversation</a>
                </p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
                <p><a href="{frontend_url}/profile">Manage notification preferences</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(recipient_email, subject, html_content)
    except EmailDeliveryError:
        return False


# ============== SPONSOR/BADGE EMAIL NOTIFICATIONS ==============

def send_sponsor_approved_email(
    user_email: str,
    user_name: str,
    company_name: str,
    parish: str,
    amount: float,
    expires_at: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send email when parish sponsorship is approved"""
    subject = f"Congratulations! Your {parish} Sponsorship is Approved! 🎉"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #10b981; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .details-card {{ background: #ecfdf5; border: 1px solid #10b981; padding: 20px; border-radius: 10px; margin: 20px 0; }}
            .benefit-item {{ padding: 8px 0; border-bottom: 1px solid #d1fae5; }}
            .benefit-item:last-child {{ border-bottom: none; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 Sponsorship Approved!</h1>
            </div>
            <div class="content">
                <h2>Congratulations {user_name}!</h2>
                <p>Great news! Your parish sponsorship application has been <strong style="color: #10b981;">APPROVED</strong>!</p>
                
                <div class="details-card">
                    <h3 style="margin-top: 0; color: #059669;">📋 Sponsorship Details</h3>
                    <p><strong>Company:</strong> {company_name}</p>
                    <p><strong>Parish:</strong> {parish}</p>
                    <p><strong>Amount:</strong> ${amount:,.2f}</p>
                    <p><strong>Active Until:</strong> {expires_at}</p>
                </div>
                
                <h3>🌟 Your Benefits</h3>
                <div class="benefit-item">✅ Company logo displayed on the {parish} parish page</div>
                <div class="benefit-item">✅ Featured in monthly impact reports</div>
                <div class="benefit-item">✅ Recognition in community newsletters</div>
                <div class="benefit-item">✅ Tax-deductible contribution receipt</div>
                
                <p style="text-align: center;">
                    <a href="{frontend_url}/premium/sponsor-parish" class="button">View Your Sponsorship</a>
                </p>
                
                <p>Thank you for supporting Jamaica Care and the {parish} community!</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_sponsor_rejected_email(
    user_email: str,
    user_name: str,
    company_name: str,
    parish: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send email when parish sponsorship is rejected"""
    subject = f"Update on Your {parish} Sponsorship Application"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .info-card {{ background: #fffbeb; border: 1px solid #f59e0b; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📋 Application Update</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name},</h2>
                <p>Thank you for your interest in sponsoring the {parish} community through Jamaica Care.</p>
                
                <div class="info-card">
                    <p>After careful review, we were unable to approve your sponsorship application for <strong>{company_name}</strong> at this time.</p>
                </div>
                
                <p>This could be due to:</p>
                <ul>
                    <li>Incomplete company information</li>
                    <li>Parish sponsorship slot already filled</li>
                    <li>Additional verification required</li>
                </ul>
                
                <p>We encourage you to:</p>
                <ul>
                    <li>Contact our support team for more details</li>
                    <li>Review and resubmit your application</li>
                    <li>Consider sponsoring a different parish</li>
                </ul>
                
                <p style="text-align: center;">
                    <a href="{frontend_url}/contact" class="button">Contact Support</a>
                </p>
                
                <p>We appreciate your commitment to supporting Jamaica's communities!</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_badge_verified_email(
    user_email: str,
    user_name: str,
    company_name: str,
    badge_type: str,
    expires_at: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send email when business badge is verified"""
    badge_colors = {
        'standard': ('#6b7280', '#4b5563'),
        'gold': ('#f59e0b', '#d97706'),
        'platinum': ('#8b5cf6', '#7c3aed')
    }
    colors = badge_colors.get(badge_type, badge_colors['standard'])
    
    subject = f"🏆 Your {badge_type.title()} Business Badge is Verified!"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, {colors[0]} 0%, {colors[1]} 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: {colors[0]}; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .badge-card {{ background: linear-gradient(135deg, {colors[0]}15 0%, {colors[1]}15 100%); border: 2px solid {colors[0]}; padding: 25px; border-radius: 15px; margin: 20px 0; text-align: center; }}
            .badge-icon {{ font-size: 48px; margin-bottom: 10px; }}
            .badge-type {{ font-size: 24px; font-weight: bold; color: {colors[0]}; text-transform: uppercase; letter-spacing: 2px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏆 Badge Verified!</h1>
            </div>
            <div class="content">
                <h2>Congratulations {user_name}!</h2>
                <p>Your business verification has been <strong style="color: #10b981;">APPROVED</strong>! You are now a verified business on Jamaica Care.</p>
                
                <div class="badge-card">
                    <div class="badge-icon">🛡️</div>
                    <div class="badge-type">{badge_type} BADGE</div>
                    <p style="margin: 10px 0 0; color: #666;">{company_name}</p>
                </div>
                
                <h3>🌟 Your Badge Benefits</h3>
                <ul>
                    <li>✅ Verified badge displayed on your profile</li>
                    <li>✅ Increased trust from the community</li>
                    <li>✅ Priority visibility in search results</li>
                    {'<li>✅ Featured in business directory</li>' if badge_type in ['gold', 'platinum'] else ''}
                    {'<li>✅ Premium support access</li>' if badge_type == 'platinum' else ''}
                </ul>
                
                <p><strong>Valid Until:</strong> {expires_at}</p>
                
                <p style="text-align: center;">
                    <a href="{frontend_url}/profile" class="button">View Your Badge</a>
                </p>
                
                <p>Thank you for being a trusted partner in Jamaica Care!</p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_badge_rejected_email(
    user_email: str,
    user_name: str,
    company_name: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send email when business badge is rejected"""
    subject = f"Update on Your Business Badge Application"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .info-card {{ background: #fffbeb; border: 1px solid #f59e0b; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📋 Application Update</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name},</h2>
                <p>Thank you for applying for a Verified Business Badge on Jamaica Care.</p>
                
                <div class="info-card">
                    <p>After review, we were unable to verify <strong>{company_name}</strong> at this time.</p>
                </div>
                
                <p>Common reasons for this include:</p>
                <ul>
                    <li>Incomplete business documentation</li>
                    <li>Unable to verify business registration</li>
                    <li>Website or contact information issues</li>
                    <li>Additional verification steps required</li>
                </ul>
                
                <p>You may reapply after addressing these concerns. Our team is happy to help!</p>
                
                <p style="text-align: center;">
                    <a href="{frontend_url}/contact" class="button">Contact Support</a>
                </p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False


def send_badge_revoked_email(
    user_email: str,
    user_name: str,
    company_name: str,
    frontend_url: str = "https://jamaica-care.com"
) -> bool:
    """Send email when business badge is revoked"""
    subject = f"Important: Your Business Badge Has Been Revoked"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: white; margin: 0; }}
            .content {{ background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; }}
            .button {{ display: inline-block; background: #3b82f6; color: white; padding: 12px 30px; text-decoration: none; border-radius: 25px; font-weight: bold; margin: 20px 0; }}
            .footer {{ background: #f5f5f5; padding: 20px; text-align: center; font-size: 12px; color: #666; border-radius: 0 0 10px 10px; }}
            .alert-card {{ background: #fef2f2; border: 1px solid #ef4444; padding: 20px; border-radius: 10px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>⚠️ Badge Revoked</h1>
            </div>
            <div class="content">
                <h2>Hello {user_name},</h2>
                
                <div class="alert-card">
                    <p>We regret to inform you that the Verified Business Badge for <strong>{company_name}</strong> has been revoked.</p>
                </div>
                
                <p>This action may have been taken due to:</p>
                <ul>
                    <li>Violation of our terms of service</li>
                    <li>Community complaints or reports</li>
                    <li>Fraudulent activity detected</li>
                    <li>Business information no longer valid</li>
                </ul>
                
                <p>If you believe this was done in error, please contact our support team immediately to discuss reinstatement.</p>
                
                <p style="text-align: center;">
                    <a href="{frontend_url}/contact" class="button">Contact Support</a>
                </p>
                
                <p>One Love,<br><strong>The Jamaica Care Team</strong></p>
            </div>
            <div class="footer">
                <p>Jamaica Care - Connecting Communities Across Jamaica</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        return send_email(user_email, subject, html_content)
    except EmailDeliveryError:
        return False
