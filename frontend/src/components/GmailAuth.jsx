import { useState } from 'react'
import { Mail, ExternalLink, Loader2 } from 'lucide-react'
import axios from 'axios'

const GmailAuth = ({ onAuthSuccess }) => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const testConnection = async () => {
    try {
      // Try with fetch first
      const response = await fetch('http://localhost:8000/test')
      const data = await response.json()
      console.log('Test connection successful with fetch:', data)
      alert('Backend connection successful with fetch!')
      
      // Also try with axios
      const axiosResponse = await axios.get('http://localhost:8000/test')
      console.log('Test connection successful with axios:', axiosResponse.data)
      alert('Backend connection successful with axios too!')
    } catch (err) {
      console.error('Test connection failed:', err)
      alert(`Backend connection failed: ${err.message}`)
    }
  }

  const handleGmailAuth = async () => {
    setLoading(true)
    setError('')
    
    try {
      console.log('Attempting to get auth URL from backend...')
      console.log('Backend URL: http://localhost:8000/api/auth/url')
      
      // Get auth URL from backend
      const response = await axios.get('http://localhost:8000/api/auth/url', {
        timeout: 10000,
        headers: {
          'Content-Type': 'application/json'
        }
      })
      console.log('Backend response:', response.data)
      const { auth_url } = response.data
      
      if (!auth_url) {
        throw new Error('No auth URL received from backend')
      }
      
      console.log('Opening popup with auth URL...')
      // Open Gmail OAuth in popup
      const popup = window.open(
        auth_url,
        'gmail-auth',
        'width=500,height=600,scrollbars=yes,resizable=yes'
      )
      
      if (!popup) {
        throw new Error('Popup blocked by browser. Please allow popups for this site.')
      }
      
      // Listen for popup close and auth code
      const checkPopup = setInterval(() => {
        if (popup.closed) {
          clearInterval(checkPopup)
          setLoading(false)
          return
        }
        
        try {
          // Check if popup URL contains the callback
          if (popup.location.href.includes('localhost:5173/oauth2callback')) {
            const urlParams = new URLSearchParams(popup.location.search)
            const authCode = urlParams.get('code')
            
            if (authCode) {
              popup.close()
              clearInterval(checkPopup)
              
              // Send auth code to backend
              handleAuthCallback(authCode)
            }
          }
        } catch (e) {
          // Cross-origin error, ignore and continue checking
        }
      }, 1000)
      
    } catch (err) {
      console.error('Gmail auth error:', err)
      console.error('Error details:', {
        message: err.message,
        code: err.code,
        response: err.response?.data,
        status: err.response?.status
      })
      
      let errorMessage = 'Failed to initiate Gmail authentication'
      
      if (err.code === 'ECONNREFUSED') {
        errorMessage = 'Cannot connect to backend server. Please ensure the backend is running on port 8000.'
      } else if (err.code === 'ETIMEDOUT') {
        errorMessage = 'Connection timeout. Please check your network connection.'
      } else if (err.response?.status === 404) {
        errorMessage = 'API endpoint not found. Please check backend configuration.'
      } else if (err.response?.status >= 500) {
        errorMessage = 'Backend server error. Please try again later.'
      } else if (err.message) {
        errorMessage = err.message
      }
      
      setError(errorMessage)
      setLoading(false)
    }
  }

  const handleAuthCallback = async (authCode) => {
    try {
      console.log('Sending auth code to backend...')
      const response = await axios.post('http://localhost:8000/api/auth/callback', {
        auth_code: authCode
      })
      
      console.log('Backend callback response:', response.data)
      
      if (response.data.message === 'Authentication successful') {
        onAuthSuccess()
      } else {
        throw new Error(response.data.message || 'Authentication failed')
      }
    } catch (err) {
      console.error('Auth callback error:', err)
      setError(err.response?.data?.detail || err.message || 'Authentication failed')
      setLoading(false)
    }
  }

  return (
    <div className="gmail-auth">
      <div className="auth-container">
        <div className="auth-header">
          <Mail className="auth-icon" />
          <h2>Connect to Gmail</h2>
          <p>Connect your Gmail account to enable AI-powered email automation</p>
        </div>
        
        <div className="auth-content">
          <div className="auth-steps">
            <div className="step">
              <div className="step-number">1</div>
              <div className="step-content">
                <h3>Click Connect Gmail</h3>
                <p>Opens secure Google authentication</p>
              </div>
            </div>
            <div className="step">
              <div className="step-number">2</div>
              <div className="step-content">
                <h3>Sign in to Google</h3>
                <p>Use your Gmail credentials</p>
              </div>
            </div>
            <div className="step">
              <div className="step-number">3</div>
              <div className="step-content">
                <h3>Grant Permissions</h3>
                <p>Allow email reading and sending</p>
              </div>
            </div>
          </div>
          
          {error && (
            <div className="error-message">
              <p>{error}</p>
            </div>
          )}
          
          <div style={{ marginBottom: '10px' }}>
            <button 
              className="btn-secondary"
              onClick={testConnection}
              style={{ marginRight: '10px' }}
            >
              Test Backend Connection
            </button>
          </div>
          
          <button 
            className="btn-primary btn-large"
            onClick={handleGmailAuth}
            disabled={loading}
          >
            {loading ? (
              <>
                <Loader2 className="btn-icon animate-spin" />
                Connecting...
              </>
            ) : (
              <>
                <Mail className="btn-icon" />
                Connect Gmail
              </>
            )}
          </button>
        </div>
        
        <div className="auth-footer">
          <p>
            <ExternalLink className="footer-icon" />
            Your credentials are secure and only used for email access
          </p>
        </div>
      </div>
    </div>
  )
}

export default GmailAuth
