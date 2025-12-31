import os
from dotenv import load_dotenv
from groq import Groq
from typing import Dict, Any
from pydantic import BaseModel

load_dotenv()

class EmailAnalysis(BaseModel):
    email_id: str
    priority: str  # High, Medium, Low
    ai_reply: str
    reasoning: str

class AIService:
    def __init__(self):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "mixtral-8x7b-32768"  # Good for analysis and generation
    
    def analyze_email(self, subject: str, sender: str, snippet: str, body: str = None) -> EmailAnalysis:
        """Analyze email for priority and generate AI reply"""
        
        # Prepare email content for analysis
        email_content = f"""
        Subject: {subject}
        From: {sender}
        Snippet: {snippet}
        {f'Body: {body}' if body else ''}
        """
        
        # Analysis prompt
        analysis_prompt = f"""
        Analyze this email and provide:
        1. Priority level (High/Medium/Low) based on urgency, importance, and sender relationship
        2. A professional, concise reply suggestion
        
        Email to analyze:
        {email_content}
        
        Respond in JSON format:
        {{
            "priority": "High/Medium/Low",
            "ai_reply": "Professional reply suggestion",
            "reasoning": "Brief explanation of priority decision"
        }}
        
        Guidelines:
        - High Priority: Urgent matters, deadlines, important clients, time-sensitive requests
        - Medium Priority: Regular business communication, meetings, general inquiries
        - Low Priority: Newsletters, promotional content, non-urgent updates
        - Reply should be professional, concise, and appropriate for business context
        - Reply should acknowledge the email and indicate next steps or timeline
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an AI assistant that analyzes emails and suggests professional replies."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Parse JSON response
            import json
            result = json.loads(result_text)
            
            return EmailAnalysis(
                email_id="",  # Will be set by calling function
                priority=result.get("priority", "Medium"),
                ai_reply=result.get("ai_reply", "Thank you for your email. I will review it and get back to you soon."),
                reasoning=result.get("reasoning", "Standard business communication")
            )
            
        except Exception as e:
            print(f"Error analyzing email: {e}")
            # Fallback response
            return EmailAnalysis(
                email_id="",
                priority="Medium",
                ai_reply="Thank you for your email. I will review it and get back to you soon.",
                reasoning="Unable to analyze - defaulting to medium priority"
            )
    
    def generate_reply(self, subject: str, sender: str, original_content: str, priority: str = "Medium") -> str:
        """Generate a specific reply for an email"""
        
        reply_prompt = f"""
        Generate a professional reply for this email:
        
        Subject: {subject}
        From: {sender}
        Priority: {priority}
        Original Content: {original_content}
        
        Guidelines:
        - Keep it professional and concise
        - Acknowledge the main points
        - Provide appropriate next steps or timeline
        - Match the tone to the priority level
        - Maximum 3-4 sentences
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional email assistant. Generate concise, appropriate replies."},
                    {"role": "user", "content": reply_prompt}
                ],
                temperature=0.4,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating reply: {e}")
            return "Thank you for your email. I will review it and respond appropriately."
