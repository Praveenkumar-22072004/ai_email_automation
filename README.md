# AI Email Automation Bot

An intelligent email management system that reads emails, detects important ones, and drafts automatic replies using AI.

## Features

- **Gmail Integration**: Connect to Gmail via OAuth2
- **AI-Powered Analysis**: Uses Groq API to analyze email priority (High/Medium/Low)
- **Auto-Reply Generation**: Generates professional reply suggestions
- **Manual Review**: Edit and approve AI suggestions before sending
- **Email Logging**: Store email history and responses in PostgreSQL

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React + Vite
- **AI**: Groq API (LLM)
- **Database**: PostgreSQL
- **Email**: Gmail API

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL
- Gmail API credentials
- Groq API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. Start the backend server:
```bash
python main.py
```

The backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:3000`

### Database Setup

1. Create PostgreSQL database:
```sql
CREATE DATABASE email_automation;
```

2. The backend will automatically create tables on first run.

## Usage

1. Open `http://localhost:3000` in your browser
2. Click "Connect Gmail" and authenticate with Google
3. Grant permissions for email reading and sending
4. Click "Fetch Emails" to load recent emails
5. Select an email to view AI analysis and suggested reply
6. Edit the reply if needed and click "Send Reply"

## API Endpoints

- `GET /api/auth/url` - Get Gmail OAuth URL
- `POST /api/auth/callback` - Handle OAuth callback
- `GET /api/emails/fetch` - Fetch recent emails
- `POST /api/emails/analyze` - Analyze email with AI
- `POST /api/emails/send-reply` - Send email reply

## Configuration

Update `.env` file with your credentials:

```env
# Gmail API
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_REDIRECT_URI=http://localhost:3000/oauth2callback

# Groq API
GROQ_API_KEY=your_groq_api_key

# Database
DATABASE_URL=postgresql://username:password@localhost:5432/email_automation
```

## Security Notes

- Gmail credentials are stored in memory only (not persistent)
- All API calls use HTTPS in production
- OAuth2 flow ensures secure authentication
- Database credentials should be kept secure

## Troubleshooting

- **CORS Issues**: Ensure backend allows frontend origin
- **OAuth Errors**: Check redirect URI in Google Console
- **Database Issues**: Verify PostgreSQL connection
- **AI API Issues**: Check Groq API key and quota

## License

MIT License
