"""
SMTP Gmail client for sending emails via Gmail SMTP
This is a simpler alternative to Gmail API that works immediately
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, Optional
from loguru import logger
from config import config


class SMTPGmailClient:
    """SMTP Gmail client for sending emails"""
    
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.gmail_address = config.GMAIL_ADDRESS
        self.gmail_app_password = config.GMAIL_APP_PASSWORD
    
    async def send_email(self, to: str, subject: str, body: str, from_email: str = None) -> Optional[Dict[str, Any]]:
        """Send email via Gmail SMTP with custom content"""
        try:
            if not to or not subject or not body:
                logger.error("Missing required email parameters")
                return None
            
            # Create message
            message = MIMEMultipart()
            message["From"] = from_email or self.gmail_address
            message["To"] = to
            message["Subject"] = subject
            
            # Add the LLM-generated body (don't modify it)
            message.attach(MIMEText(body, "plain"))
            
            # Add signature separately
            signature = f"\n\n--\nSent via ModuMentor Bot\nFrom: {self.gmail_address}"
            message.attach(MIMEText(signature, "plain"))
            
            # Create secure connection and send email
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.gmail_address, self.gmail_app_password)
                
                text = message.as_string()
                server.sendmail(self.gmail_address, to, text)
            
            logger.info(f"Email sent successfully via SMTP to {to}")
            
            return {
                'status': 'sent',
                'to': to,
                'subject': subject,
                'message_id': f'smtp_{hash(text)}',
                'method': 'SMTP'
            }
        
        except Exception as e:
            logger.error(f"Error sending email via SMTP: {e}")
            return None
    
    async def read_emails(self, query: str = "", max_results: int = 10) -> Optional[Dict[str, Any]]:
        """SMTP doesn't support reading emails - return demo data"""
        return {
            'emails': [
                {
                    'subject': 'SMTP Demo - Reading not supported',
                    'from': 'system@modumentor.bot',
                    'body': 'SMTP only supports sending emails. Use Gmail API for reading.',
                    'date': '2024-01-21',
                    'read': True
                }
            ],
            'total': 1,
            'note': 'SMTP only supports sending emails'
        }


def get_smtp_setup_instructions():
    """Get instructions for setting up Gmail SMTP"""
    return """
🔧 Gmail SMTP Setup (Alternative to Gmail API)

📧 This is simpler than Gmail API and works immediately!

📋 Steps:
1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to: https://myaccount.google.com/security
   - Click "2-Step Verification"
   - Scroll down to "App passwords"
   - Generate password for "Mail"
   - Copy the 16-character password

3. Update your .env file:
   GMAIL_ADDRESS=your_email@gmail.com
   GMAIL_APP_PASSWORD=your_16_char_app_password

4. Restart your bot

✅ Pros:
- Simple setup (5 minutes)
- Works immediately
- No Google Cloud Console needed
- Sends from your actual Gmail

❌ Cons:
- Can't read emails (only send)
- Requires app password
- Less secure than OAuth2

💡 Perfect for: Testing and personal use
🏢 For production: Use Gmail API with proper OAuth2
"""


