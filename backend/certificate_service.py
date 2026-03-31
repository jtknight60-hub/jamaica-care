"""
Certificate Generation Service for Jamaica Care
Generates PDF certificates for volunteers who complete training
"""
import os
import io
import base64
from datetime import datetime, timezone
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import httpx
import logging

logger = logging.getLogger(__name__)

# SendGrid config
SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
SENDGRID_SENDER_EMAIL = os.environ.get('SENDGRID_SENDER_EMAIL', 'noreply@jamaica-care.com')


def generate_certificate_pdf(volunteer_name: str, completion_date: datetime, certificate_id: str) -> bytes:
    """
    Generate a PDF certificate for a volunteer
    Returns the PDF as bytes
    """
    buffer = io.BytesIO()
    
    # Create landscape A4 PDF
    c = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)
    
    # Colors
    primary_blue = HexColor('#1e3a8a')
    accent_blue = HexColor('#3b82f6')
    gold = HexColor('#f59e0b')
    dark_text = HexColor('#1e293b')
    muted_text = HexColor('#64748b')
    
    # Background border
    c.setStrokeColor(primary_blue)
    c.setLineWidth(3)
    c.rect(30, 30, width - 60, height - 60)
    
    # Inner decorative border
    c.setStrokeColor(gold)
    c.setLineWidth(1)
    c.rect(45, 45, width - 90, height - 90)
    
    # Platform name at top
    c.setFillColor(primary_blue)
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 80, "Jamaica Care")
    
    # Subtitle
    c.setFillColor(accent_blue)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 105, "Empowering Abilities, Creating Possibilities")
    
    # Certificate title
    c.setFillColor(gold)
    c.setFont("Helvetica-Bold", 36)
    c.drawCentredString(width / 2, height - 170, "Certificate of Completion")
    
    # "This certifies that"
    c.setFillColor(muted_text)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 220, "This certifies that")
    
    # Volunteer name
    c.setFillColor(dark_text)
    c.setFont("Helvetica-Bold", 32)
    c.drawCentredString(width / 2, height - 260, volunteer_name)
    
    # Decorative line under name
    c.setStrokeColor(gold)
    c.setLineWidth(2)
    name_width = c.stringWidth(volunteer_name, "Helvetica-Bold", 32)
    c.line(width/2 - name_width/2 - 20, height - 275, width/2 + name_width/2 + 20, height - 275)
    
    # Description
    c.setFillColor(muted_text)
    c.setFont("Helvetica", 14)
    c.drawCentredString(width / 2, height - 310, "has successfully completed the")
    
    # Course name
    c.setFillColor(primary_blue)
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 340, "Jamaica Care Volunteer Training Program")
    
    # Course details
    c.setFillColor(muted_text)
    c.setFont("Helvetica", 12)
    c.drawCentredString(width / 2, height - 370, "Including: Disability Etiquette • Safety & Boundaries • Platform Guidelines")
    
    # And is now certified
    c.setFillColor(dark_text)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 410, "and is hereby certified as a Verified Jamaica Care Volunteer")
    
    # Date
    formatted_date = completion_date.strftime("%B %d, %Y")
    c.setFillColor(muted_text)
    c.setFont("Helvetica", 12)
    c.drawCentredString(width / 2, height - 460, f"Issued on {formatted_date}")
    
    # Certificate ID
    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, height - 480, f"Certificate ID: {certificate_id}")
    
    # Signature line (left)
    c.setStrokeColor(muted_text)
    c.setLineWidth(1)
    c.line(150, 80, 350, 80)
    c.setFont("Helvetica", 10)
    c.drawCentredString(250, 65, "Jamaica Care Platform")
    
    # Signature line (right)
    c.line(width - 350, 80, width - 150, 80)
    c.drawCentredString(width - 250, 65, "Training Coordinator")
    
    # Footer
    c.setFillColor(accent_blue)
    c.setFont("Helvetica", 9)
    c.drawCentredString(width / 2, 40, "www.jamaica-care.com • Connecting people with disabilities to support across Jamaica")
    
    c.save()
    buffer.seek(0)
    return buffer.getvalue()


async def send_certificate_email(
    recipient_email: str,
    recipient_name: str,
    certificate_pdf: bytes,
    certificate_id: str
) -> bool:
    """
    Send the certificate via email using SendGrid
    """
    if not SENDGRID_API_KEY:
        logger.error("SendGrid API key not configured")
        return False
    
    # Encode PDF as base64
    pdf_base64 = base64.b64encode(certificate_pdf).decode('utf-8')
    
    # Email content
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #1e293b; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #1e3a8a, #3b82f6); padding: 30px; text-align: center; border-radius: 12px 12px 0 0; }}
            .header h1 {{ color: white; margin: 0; font-size: 24px; }}
            .content {{ background: #f8fafc; padding: 30px; border-radius: 0 0 12px 12px; }}
            .highlight {{ background: #fff; border-left: 4px solid #f59e0b; padding: 15px; margin: 20px 0; }}
            .button {{ display: inline-block; background: #1e3a8a; color: white; padding: 12px 30px; text-decoration: none; border-radius: 8px; margin-top: 20px; }}
            .footer {{ text-align: center; padding: 20px; color: #64748b; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 Congratulations, {recipient_name}!</h1>
            </div>
            <div class="content">
                <p>You have successfully completed the <strong>Jamaica Care Volunteer Training Program</strong>!</p>
                
                <div class="highlight">
                    <strong>What this means:</strong>
                    <ul>
                        <li>You are now a <strong>Verified Volunteer</strong> on Jamaica Care</li>
                        <li>Your profile will display a verification badge</li>
                        <li>You can now help people in need across Jamaica's 14 parishes</li>
                    </ul>
                </div>
                
                <p>Your official certificate is attached to this email. You can download and print it for your records.</p>
                
                <p><strong>Certificate ID:</strong> {certificate_id}</p>
                
                <p>Thank you for joining our mission to empower abilities and create possibilities for people with disabilities in Jamaica.</p>
                
                <p>
                    <a href="https://jamaica-care.com/volunteer-dashboard" class="button">
                        Go to Volunteer Dashboard
                    </a>
                </p>
            </div>
            <div class="footer">
                <p>Jamaica Care • Connecting people with disabilities to support across all 14 parishes</p>
                <p>© 2026 Jamaica Care. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # SendGrid API request
    payload = {
        "personalizations": [{
            "to": [{"email": recipient_email, "name": recipient_name}],
            "subject": "🎓 Your Jamaica Care Volunteer Certificate"
        }],
        "from": {
            "email": SENDGRID_SENDER_EMAIL,
            "name": "Jamaica Care"
        },
        "content": [
            {"type": "text/html", "value": html_content}
        ],
        "attachments": [{
            "content": pdf_base64,
            "filename": f"Jamaica_Care_Certificate_{certificate_id}.pdf",
            "type": "application/pdf",
            "disposition": "attachment"
        }]
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={
                    "Authorization": f"Bearer {SENDGRID_API_KEY}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=30.0
            )
            
            if response.status_code in [200, 202]:
                logger.info(f"Certificate email sent to {recipient_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code} - {response.text}")
                return False
    except Exception as e:
        logger.error(f"Failed to send certificate email: {str(e)}")
        return False
