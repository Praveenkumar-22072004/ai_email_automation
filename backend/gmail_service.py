import os
import base64
from typing import List, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from pydantic import BaseModel
from datetime import datetime

class Email(BaseModel):
    id: str
    subject: str
    sender: str
    date: str
    snippet: str
    body: Optional[str] = None

class GmailService:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.send']
        self.CLIENT_SECRETS_FILE = {
            "web": {
                "client_id": os.getenv("GMAIL_CLIENT_ID"),
                "client_secret": os.getenv("GMAIL_CLIENT_SECRET"),
                "redirect_uris": [os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/callback")],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        }
    
    def get_auth_url(self) -> str:
        """Get Gmail OAuth2 authorization URL"""
        flow = Flow.from_client_config(
            self.CLIENT_SECRETS_FILE,
            scopes=self.SCOPES
        )
        flow.redirect_uri = os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/callback")
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        return auth_url
    
    def get_credentials(self, auth_code: str) -> Credentials:
        """Exchange authorization code for credentials"""
        flow = Flow.from_client_config(
            self.CLIENT_SECRETS_FILE,
            scopes=self.SCOPES
        )
        flow.redirect_uri = os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/callback")
        flow.fetch_token(code=auth_code)
        return flow.credentials
    
    def get_gmail_service(self, credentials: Credentials):
        """Build Gmail service object"""
        return build('gmail', 'v1', credentials=credentials)
    
    def fetch_recent_emails(self, credentials: Credentials, max_results: int = 10) -> List[Email]:
        """Fetch recent emails from Gmail"""
        try:
            service = self.get_gmail_service(credentials)
            
            # Get messages from inbox
            results = service.users().messages().list(
                userId='me',
                labelIds=['INBOX'],
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                msg = service.users().messages().get(
                    userId='me', 
                    id=message['id'],
                    format='metadata',
                    metadataHeaders=['Subject', 'From', 'Date']
                ).execute()
                
                # Extract headers
                headers = {h['name']: h['value'] for h in msg['payload'].get('headers', [])}
                
                # Get full body for snippet
                full_msg = service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='full'
                ).execute()
                
                email = Email(
                    id=msg['id'],
                    subject=headers.get('Subject', '(No Subject)'),
                    sender=headers.get('From', 'Unknown Sender'),
                    date=headers.get('Date', ''),
                    snippet=full_msg.get('snippet', ''),
                    body=self._extract_body(full_msg)
                )
                emails.append(email)
            
            return emails
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def _extract_body(self, message: dict) -> Optional[str]:
        """Extract email body from message payload"""
        payload = message.get('payload', {})
        
        if 'parts' in payload:
            # Multipart message
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain' and 'data' in part['body']:
                    return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
        elif 'body' in payload and 'data' in payload['body']:
            # Single part message
            return base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        
        return None
    
    def send_email(self, credentials: Credentials, to: str, subject: str, body: str) -> bool:
        """Send email via Gmail API"""
        try:
            service = self.get_gmail_service(credentials)
            
            message = f"From: me\r\nTo: {to}\r\nSubject: {subject}\r\n\r\n{body}"
            raw_message = base64.urlsafe_b64encode(message.encode('utf-8')).decode('utf-8')
            
            service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            return True
            
        except HttpError as error:
            print(f'An error occurred while sending email: {error}')
            return False
