import { useState } from 'react'
import { Mail, Clock, AlertTriangle, CheckCircle, Bot } from 'lucide-react'

const EmailList = ({ emails, onSelectEmail, selectedEmailId }) => {
  console.log('EmailList received emails:', emails)
  console.log('Number of emails in EmailList:', emails.length)
  const getPriorityIcon = (priority) => {
    switch (priority?.toLowerCase()) {
      case 'high':
        return <AlertTriangle className="priority-icon high" />
      case 'medium':
        return <Clock className="priority-icon medium" />
      case 'low':
        return <CheckCircle className="priority-icon low" />
      default:
        return <Clock className="priority-icon medium" />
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

  const formatDate = (dateString) => {
    try {
      const date = new Date(dateString)
      return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    } catch {
      return dateString
    }
  }

  const truncateText = (text, maxLength = 100) => {
    if (text.length <= maxLength) return text
    return text.substring(0, maxLength) + '...'
  }

  return (
    <div className="email-list">
      <div className="email-list-header">
        <h3>Recent Emails</h3>
        <div className="email-count">
          {emails.length} emails
        </div>
      </div>
      
      <div className="email-items">
        {emails.length === 0 ? (
          <div className="empty-state">
            <Mail className="empty-icon" />
            <p>No emails found</p>
            <p className="empty-subtext">Click "Fetch Emails" to load your recent messages</p>
          </div>
        ) : (
          emails.map((email) => (
            <div
              key={email.id}
              className={`email-item ${selectedEmailId === email.id ? 'selected' : ''}`}
              onClick={() => onSelectEmail(email)}
            >
              <div className="email-header">
                <div className="email-sender">
                  {email.sender.split('<')[0].trim() || email.sender}
                </div>
                <div className="email-date">
                  {formatDate(email.date)}
                </div>
              </div>
              
              <div className="email-subject">
                {email.subject || '(No Subject)'}
              </div>
              
              <div className="email-snippet">
                {truncateText(email.snippet)}
              </div>
              
              <div className="email-footer">
                <div className={`priority-badge ${getPriorityColor(email.priority)}`}>
                  {getPriorityIcon(email.priority)}
                  <span>{email.priority || 'Medium'}</span>
                </div>
                
                {email.ai_reply && (
                  <div className="ai-indicator">
                    <Bot className="ai-icon" />
                    <span>AI Reply Available</span>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

export default EmailList
