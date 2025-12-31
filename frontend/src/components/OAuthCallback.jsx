import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Loader2, CheckCircle, AlertCircle } from 'lucide-react'
import axios from 'axios'

const OAuthCallback = () => {
  const [status, setStatus] = useState('loading')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    const handleCallback = async () => {
      try {
        // Get auth code from URL parameters
        const urlParams = new URLSearchParams(window.location.search)
        const authCode = urlParams.get('code')
        const errorParam = urlParams.get('error')

        if (errorParam) {
          setError(`Authentication failed: ${errorParam}`)
          setStatus('error')
          return
        }

        if (!authCode) {
          setError('No authorization code received')
          setStatus('error')
          return
        }

        // Send auth code to backend
        const response = await axios.post('http://localhost:8000/api/auth/callback', {
          auth_code: authCode
        })

        if (response.data.message === 'Authentication successful') {
          setStatus('success')
          // Redirect to main app after successful auth
          setTimeout(() => {
            navigate('/', { state: { authenticated: true } })
          }, 1500)
        } else {
          setError('Authentication failed')
          setStatus('error')
        }
      } catch (err) {
        setError('Failed to complete authentication')
        setStatus('error')
      }
    }

    handleCallback()
  }, [navigate])

  return (
    <div className="oauth-callback">
      <div className="callback-container">
        {status === 'loading' && (
          <div className="callback-status loading">
            <Loader2 className="status-icon animate-spin" />
            <h2>Completing Authentication...</h2>
            <p>Please wait while we verify your credentials</p>
          </div>
        )}

        {status === 'success' && (
          <div className="callback-status success">
            <CheckCircle className="status-icon" />
            <h2>Authentication Successful!</h2>
            <p>Redirecting you to the email dashboard...</p>
          </div>
        )}

        {status === 'error' && (
          <div className="callback-status error">
            <AlertCircle className="status-icon" />
            <h2>Authentication Failed</h2>
            <p>{error}</p>
            <button 
              className="btn-primary"
              onClick={() => navigate('/')}
            >
              Try Again
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default OAuthCallback
