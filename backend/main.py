from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from api_endpoints import router

load_dotenv()

app = FastAPI(title="AI Email Automation Bot", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["emails", "auth"])

# Pydantic models
class Email(BaseModel):
    id: str
    subject: str
    sender: str
    date: str
    snippet: str
    body: Optional[str] = None

class EmailAnalysis(BaseModel):
    email: Email
    priority: str  # High, Medium, Low
    ai_reply: str

class AuthToken(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None

# Routes
@app.get("/")
async def root():
    return {"message": "AI Email Automation Bot API"}

@app.get("/test")
async def test_endpoint():
    return {"message": "Backend is accessible", "timestamp": "2025-12-29"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
