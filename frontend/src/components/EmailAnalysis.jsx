import { useState, useEffect } from 'react'
import { Bot, Send, Edit2, CheckCircle, AlertTriangle, Clock, Loader2 } from 'lucide-react'
import axios from 'axios'

const EmailAnalysis = ({ email, onReplySent }) => {
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)
  const [editingReply, setEditingReply] = useState(false)
  const [replyText, setReplyText] = useState('')
  const [sending, setSending] = useState(false)

  useEffect(() => {
    if (email && !email.ai_reply) {
      analyzeEmail()
    } else if (email) {
      setAnalysis({
        priority: email.priority,
        ai_reply: email.ai_reply
      })
      setReplyText(email.ai_reply || '')
    }
  }, [email])

  const analyzeEmail = async () => {
    setLoading(true)
    try {
      const response = await axios.post('http://localhost:8000/api/emails/analyze', {
        email_id: email.id,
        analyze: true
      })
      
      setAnalysis({
        priority: response.data.priority,
        ai_reply: response.data.ai_reply
      })
      setReplyText(response.data.ai_reply)
    } catch (error) {
      console.error('Failed to analyze email:', error)
    } finally {
      setLoading(false)
    }
  }

  const getPriorityIcon = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'high':
        return <AlertTriangle className="priority-icon" />
      case 'medium':
        return <Clock className="priority-icon" />
      case 'low':
        return <CheckCircle className="priority-icon" />
      default:
        return <Clock className="priority-icon" />
    }
  }

  const getPriorityColor = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'high':
        return 'priority-high'
      case 'medium':
        return 'priority-medium'
      case 'low':
        return 'priority-low'
      default:
        return 'priority-medium'
    }
  }

  const handleSendReply = async () => {
    setSending(true)
    try {
      // Extract email address from sender
      const senderEmail = email.sender.includes('<') 
        ? email.sender.split('<')[1].split('>')[0]
        : email.sender

      console.log('Sending reply to:', senderEmail)
      console.log('Email ID:', email.id)
      console.log('Reply text:', replyText)

      const response = await axios.post('http://localhost:8000/api/emails/send-reply', {
        email_id: email.id,
        to: senderEmail,
        subject: `Re: ${email.subject}`,
        reply_text: replyText
      })
      
      console.log('Send reply response:', response.data)
      alert(response.data.message || 'Reply sent successfully!')
      onReplySent && onReplySent()
    } catch (error) {
      console.error('Failed to send reply:', error)
      console.error('Error details:', {
        message: error.message,
        code: error.code,
        response: error.response?.data,
        status: error.response?.status
      })
      alert(`Failed to send reply: ${error.response?.data?.detail || error.message}`)
    } finally {
      setSending(false)
    }
  }

  const formatDate = (dateString) => {
    try {
      const date = new Date(dateString)
      return date.toLocaleDateString('en-US', {
        weekday: 'long',
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    } catch {
      return dateString
    }
  }

  if (!email) return null

  return (
    <div className="email-analysis">
      <div className="analysis-header">
        <h3>Email Analysis</h3>
        {loading && (
          <div className="analysis-loading">
            <Loader2 className="animate-spin" />
            <span>Analyzing with AI...</span>
          </div>
        )}
      </div>

      <div className="email-details">
        <div className="detail-row">
          <span className="detail-label">From:</span>
          <span className="detail-value">{email.sender}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Date:</span>
          <span className="detail-value">{formatDate(email.date)}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Subject:</span>
          <span className="detail-value">{email.subject}</span>
        </div>
      </div>

      <div className="email-content">
        <h4>Email Content</h4>
        <div className="email-body">
          {email.body || email.snippet}
        </div>
      </div>

      {analysis && (
        <div className="ai-analysis">
          <div className="analysis-section">
            <div className="section-header">
              <Bot className="section-icon" />
              <h4>AI Priority Analysis</h4>
            </div>
            <div className={`priority-badge large ${getPriorityColor(analysis.priority)}`}>
              {getPriorityIcon(analysis.priority)}
              <span>{analysis.priority} Priority</span>
            </div>
          </div>

          <div className="reply-section">
            <div className="section-header">
              <Bot className="section-icon" />
              <h4>AI Suggested Reply</h4>
            </div>
            
            <div className="reply-container">
              {editingReply ? (
                <div className="reply-editor">
                  <textarea
                    value={replyText}
                    onChange={(e) => setReplyText(e.target.value)}
                    className="reply-textarea"
                    placeholder="Edit your reply..."
                    rows="6"
                  />
                  <div className="editor-actions">
                    <button 
                      className="btn-secondary"
                      onClick={() => {
                        setEditingReply(false)
                        setReplyText(analysis.ai_reply)
                      }}
                    >
                      Cancel
                    </button>
                    <button 
                      className="btn-primary"
                      onClick={() => setEditingReply(false)}
                    >
                      <CheckCircle className="btn-icon" />
                      Save Changes
                    </button>
                  </div>
                </div>
              ) : (
                <div className="reply-display">
                  <div className="reply-text">
                    {replyText}
                  </div>
                  <div className="reply-actions">
                    <button 
                      className="btn-secondary btn-small"
                      onClick={() => setEditingReply(true)}
                    >
                      <Edit2 className="btn-icon" />
                      Edit
                    </button>
                    <button 
                      className="btn-primary"
                      onClick={handleSendReply}
                      disabled={sending}
                    >
                      {sending ? (
                        <>
                          <Loader2 className="btn-icon animate-spin" />
                          Sending...
                        </>
                      ) : (
                        <>
                          <Send className="btn-icon" />
                          Send Reply
                        </>
                      )}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default EmailAnalysis
