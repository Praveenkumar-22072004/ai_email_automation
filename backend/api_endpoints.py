from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import RedirectResponse
from typing import List, Optional
import json
from pydantic import BaseModel

from gmail_service import GmailService, Email
from ai_service import AIService, EmailAnalysis

# Database setup - make optional
try:
    from database import get_db, EmailLog, create_tables
    create_tables()
    USE_DATABASE = True
except Exception as e:
    print(f"Database not available, running without database: {e}")
    USE_DATABASE = False

router = APIRouter()
gmail_service = GmailService()
ai_service = AIService()

# Pydantic models for API
class EmailResponse(BaseModel):
    id: str
    subject: str
    sender: str
    date: str
    snippet: str
    priority: Optional[str] = None
    ai_reply: Optional[str] = None

class AuthUrlResponse(BaseModel):
    auth_url: str

class TokenRequest(BaseModel):
    auth_code: str

class EmailAnalysisRequest(BaseModel):
    email_id: str
    analyze: bool = True

class SendReplyRequest(BaseModel):
    email_id: str
    to: str
    subject: str
    reply_text: str

# In-memory storage for credentials and emails (in production, use secure storage)
user_credentials = {}
email_cache = {}

@router.get("/auth/url", response_model=AuthUrlResponse)
async def get_auth_url():
    """Get Gmail OAuth2 authorization URL"""
    try:
        auth_url = gmail_service.get_auth_url()
        return AuthUrlResponse(auth_url=auth_url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate auth URL: {str(e)}")

@router.post("/auth/callback")
async def auth_callback(request: TokenRequest):
    """Handle OAuth2 callback and store credentials"""
    try:
        credentials = gmail_service.get_credentials(request.auth_code)
        
        # Store credentials (in production, use secure storage like Redis)
        session_id = "user_session"  # In production, use proper session management
        user_credentials[session_id] = credentials
        
        return {"message": "Authentication successful", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Authentication failed: {str(e)}")

@router.get("/emails/fetch", response_model=List[EmailResponse])
async def fetch_emails(max_results: int = 10, session_id: str = "user_session"):
    """Fetch recent emails from Gmail"""
    try:
        credentials = user_credentials.get(session_id)
        if not credentials:
            raise HTTPException(status_code=401, detail="Not authenticated")
        
        emails = gmail_service.fetch_recent_emails(credentials, max_results)
        
        # Store emails in cache (or database if available)
        if USE_DATABASE:
            db = next(get_db())
            try:
                for email in emails:
                    # Check if email already exists
                    existing = db.query(EmailLog).filter(EmailLog.id == email.id).first()
                    if not existing:
                        email_log = EmailLog(
                            id=email.id,
                            subject=email.subject,
                            sender=email.sender,
                            date=email.date,
                            snippet=email.snippet,
                            body=email.body,
                            priority="Medium"  # Default priority for new emails
                        )
                        db.add(email_log)
                db.commit()
            finally:
                db.close()
        else:
            # Use in-memory cache
            for email in emails:
                email_cache[email.id] = {
                    'id': email.id,
                    'subject': email.subject,
                    'sender': email.sender,
                    'date': email.date,
                    'snippet': email.snippet,
                    'body': email.body,
                    'priority': None,
                    'ai_reply': None
                }
        
        # Convert to response format
        response = [
            EmailResponse(
                id=email.id,
                subject=email.subject,
                sender=email.sender,
                date=email.date,
                snippet=email.snippet
            )
            for email in emails
        ]
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch emails: {str(e)}")

@router.post("/emails/analyze", response_model=EmailResponse)
async def analyze_email(request: EmailAnalysisRequest, session_id: str = "user_session"):
    """Analyze email for priority and generate AI reply"""
    try:
        # Get email from cache or database
        email_data = None
        
        if USE_DATABASE:
            db = next(get_db())
            try:
                email_log = db.query(EmailLog).filter(EmailLog.id == request.email_id).first()
                if email_log:
                    email_data = {
                        'id': email_log.id,
                        'subject': email_log.subject,
                        'sender': email_log.sender,
                        'date': email_log.date,
                        'snippet': email_log.snippet,
                        'body': email_log.body
                    }
            finally:
                db.close()
        else:
            # Use in-memory cache
            email_data = email_cache.get(request.email_id)
        
        if not email_data:
            raise HTTPException(status_code=404, detail="Email not found")
        
        # Analyze with AI if requested
        if request.analyze:
            analysis = ai_service.analyze_email(
                email_data['subject'],
                email_data['sender'],
                email_data['snippet'],
                email_data['body']
            )
            
            # Update cache or database with analysis results
            if USE_DATABASE:
                db = next(get_db())
                try:
                    email_log = db.query(EmailLog).filter(EmailLog.id == request.email_id).first()
                    if email_log:
                        email_log.priority = analysis.priority
                        email_log.ai_reply = analysis.ai_reply
                        email_log.ai_reasoning = analysis.reasoning
                        db.commit()
                finally:
                    db.close()
            else:
                # Update cache
                email_cache[request.email_id].update({
                    'priority': analysis.priority,
                    'ai_reply': analysis.ai_reply
                })
        
        return EmailResponse(
            id=email_data['id'],
            subject=email_data['subject'],
            sender=email_data['sender'],
            date=email_data['date'],
            snippet=email_data['snippet'],
            priority=email_cache.get(request.email_id, {}).get('priority'),
            ai_reply=email_cache.get(request.email_id, {}).get('ai_reply')
        )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze email: {str(e)}")

@router.post("/emails/send-reply")
async def send_reply(request: SendReplyRequest, session_id: str = "user_session"):
    """Send reply to email"""
    try:
        credentials = user_credentials.get(session_id)
        if not credentials:
            # For demo purposes, just update database without actually sending
            if USE_DATABASE:
                db = next(get_db())
                try:
                    email_log = db.query(EmailLog).filter(EmailLog.id == request.email_id).first()
                    if email_log:
                        email_log.user_modified_reply = request.reply_text
                        email_log.reply_sent = "sent"
                        db.commit()
                    return {"message": "Reply saved successfully (demo mode - no Gmail credentials)"}
                finally:
                    db.close()
            else:
                # Update cache
                if request.email_id in email_cache:
                    email_cache[request.email_id]['reply_sent'] = "sent"
                    email_cache[request.email_id]['user_modified_reply'] = request.reply_text
                return {"message": "Reply saved successfully (demo mode - no Gmail credentials)"}
        
        # Send email if credentials are available
        success = gmail_service.send_email(
            credentials,
            request.to,
            request.subject,
            request.reply_text
        )
        
        if success:
            # Update cache or database
            if USE_DATABASE:
                db = next(get_db())
                try:
                    email_log = db.query(EmailLog).filter(EmailLog.id == request.email_id).first()
                    if email_log:
                        email_log.user_modified_reply = request.reply_text
                        email_log.reply_sent = "sent"
                        db.commit()
                finally:
                    db.close()
            else:
                # Update cache
                if request.email_id in email_cache:
                    email_cache[request.email_id]['reply_sent'] = "sent"
                    email_cache[request.email_id]['user_modified_reply'] = request.reply_text
            
            return {"message": "Reply sent successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to send reply")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send reply: {str(e)}")

@router.get("/emails/logs", response_model=List[EmailResponse])
async def get_email_logs(limit: int = 50):
    """Get email logs from database or cache"""
    try:
        if USE_DATABASE:
            db = next(get_db())
            try:
                logs = db.query(EmailLog).order_by(EmailLog.created_at.desc()).limit(limit).all()
                
                return [
                    EmailResponse(
                        id=log.id,
                        subject=log.subject,
                        sender=log.sender,
                        date=log.date,
                        snippet=log.snippet,
                        priority=log.priority,
                        ai_reply=log.ai_reply
                    )
                    for log in logs
                ]
            finally:
                db.close()
        else:
            # Return from cache
            emails = list(email_cache.values())[-limit:]
            return [
                EmailResponse(
                    id=email['id'],
                    subject=email['subject'],
                    sender=email['sender'],
                    date=email['date'],
                    snippet=email['snippet'],
                    priority=email.get('priority'),
                    ai_reply=email.get('ai_reply')
                )
                for email in emails
            ]
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get email logs: {str(e)}")
