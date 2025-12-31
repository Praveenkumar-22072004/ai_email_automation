import { useState, useEffect } from 'react'
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom'
import { Mail, Bot, Send, CheckCircle, AlertCircle, Clock } from 'lucide-react'
import './App.css'
import GmailAuth from './components/GmailAuth'
import EmailList from './components/EmailList'
import EmailAnalysis from './components/EmailAnalysis'
import OAuthCallback from './components/OAuthCallback'
import axios from 'axios'

// Configure axios defaults
axios.defaults.timeout = 10000
axios.defaults.headers.common['Content-Type'] = 'application/json'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(true) // Temporarily set to true for testing
  const [emails, setEmails] = useState([])
  const [loading, setLoading] = useState(false)
  const [selectedEmail, setSelectedEmail] = useState(null)
  const navigate = useNavigate()
  const location = useLocation()

  useEffect(() => {
    // Check if user is authenticated from navigation state
    if (location.state?.authenticated) {
      setIsAuthenticated(true)
    }
  }, [location])

  const fetchEmails = async () => {
    setLoading(true)
    try {
      console.log('Fetching emails from database...')
      const response = await axios.get('http://localhost:8000/api/emails/logs?limit=20')
      console.log('Emails fetched from database:', response.data)
      console.log('Number of emails:', response.data.length)
      setEmails(response.data)
      console.log('Emails state set:', response.data)
    } catch (error) {
      console.error('Failed to fetch emails from database:', error)
      console.error('Error details:', {
        message: error.message,
        code: error.code,
        response: error.response?.data,
        status: error.response?.status
      })
    } finally {
      setLoading(false)
    }
  }

  const handleEmailSelect = async (email) => {
    setSelectedEmail(email)
    
    // If email doesn't have AI analysis, fetch it
    if (!email.ai_reply) {
      try {
        const response = await axios.post('http://localhost:8000/api/emails/analyze', {
          email_id: email.id,
          analyze: true
        })
        
        // Update email in the list with analysis
        setEmails(prevEmails => 
          prevEmails.map(e => 
            e.id === email.id 
              ? { ...e, priority: response.data.priority, ai_reply: response.data.ai_reply }
              : e
          )
        )
        
        // Update selected email with analysis
        setSelectedEmail({
          ...email,
          priority: response.data.priority,
          ai_reply: response.data.ai_reply
        })
      } catch (error) {
        console.error('Failed to analyze email:', error)
      }
    }
  }

  const handleReplySent = () => {
    // Update email status in the list
    if (selectedEmail) {
      setEmails(prevEmails => 
        prevEmails.map(e => 
          e.id === selectedEmail.id 
            ? { ...e, reply_sent: 'sent' }
            : e
        )
      )
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div className="logo">
            <Bot className="logo-icon" />
            <h1>AI Email Automation Bot</h1>
          </div>
          <div className="header-status">
            {isAuthenticated ? (
              <div className="status-connected">
                <CheckCircle className="status-icon" />
                <span>Connected to Gmail</span>
              </div>
            ) : (
              <div className="status-disconnected">
                <AlertCircle className="status-icon" />
                <span>Not connected</span>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="app-main">
        <Routes>
          <Route path="/oauth2callback" element={<OAuthCallback />} />
          <Route path="/" element={
            !isAuthenticated ? (
              <GmailAuth onAuthSuccess={() => setIsAuthenticated(true)} />
            ) : (
              <div className="email-dashboard">
                <div className="dashboard-header">
                  <h2>Email Dashboard</h2>
                  <div className="debug-info">
                    <small>Debug: {emails.length} emails loaded</small>
                  </div>
                  <div className="action-buttons">
                    <button 
                      className="btn-primary"
                      onClick={fetchEmails}
                      disabled={loading}
                    >
                      <Mail className="btn-icon" />
                      {loading ? 'Fetching...' : 'Fetch Emails'}
                    </button>
                  </div>
                </div>

                <div className="dashboard-content">
                  <div className="email-list-section">
                    <EmailList 
                      emails={emails}
                      onSelectEmail={handleEmailSelect}
                      selectedEmailId={selectedEmail?.id}
                    />
                  </div>
                  
                  <div className="email-analysis-section">
                    {selectedEmail ? (
                      <EmailAnalysis 
                        email={selectedEmail}
                        onReplySent={handleReplySent}
                      />
                    ) : (
                      <div className="no-selection">
                        <Mail className="no-selection-icon" />
                        <p>Select an email to view AI analysis and suggested reply</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )
          } />
        </Routes>
      </main>
    </div>
  )
}

export default App
