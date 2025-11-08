import React, { useState, useRef, useEffect } from 'react'
import { chatAPI } from '../services/api'
import './ChatWindow.css'

const ChatWindow = () => {
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [useReasoning, setUseReasoning] = useState(false)
  const [apiResponse, setApiResponse] = useState(null)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendMessage = async (e) => {
    e.preventDefault()
    if (!inputMessage.trim() || isLoading) return

    const userMessage = inputMessage.trim()
    setInputMessage('')
    setIsLoading(true)

    // Add user message to chat
    const newUserMessage = {
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, newUserMessage])

    try {
      // Call API
      const response = await chatAPI.sendMessage(
        userMessage,
        sessionId,
        useReasoning
      )

      // Store session ID if provided
      if (response.session_id) {
        setSessionId(response.session_id)
      }

      // Store full API response for display
      setApiResponse(response)

      // Add assistant response to chat
      const assistantMessage = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        reasoning_steps: response.reasoning_steps,
        tokens_used: response.tokens_used,
        model_used: response.model_used,
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: `Error: ${error.detail || error.message || 'Failed to get response'}`,
        timestamp: new Date().toISOString(),
        isError: true,
      }
      setMessages((prev) => [...prev, errorMessage])
      setApiResponse({ error: error.detail || error.message })
    } finally {
      setIsLoading(false)
    }
  }

  const handleClearChat = () => {
    setMessages([])
    setApiResponse(null)
    setSessionId(null)
  }

  return (
    <div className="chat-container">
      <div className="chat-window">
        <div className="chat-header">
          <h2>Chat</h2>
          <div className="chat-controls">
            <label className="toggle-label">
              <input
                type="checkbox"
                checked={useReasoning}
                onChange={(e) => setUseReasoning(e.target.checked)}
              />
              Use Reasoning
            </label>
            <button onClick={handleClearChat} className="clear-btn">
              Clear Chat
            </button>
          </div>
        </div>

        <div className="messages-container">
          {messages.length === 0 && (
            <div className="welcome-message">
              <p>👋 Welcome! Start a conversation by typing a message below.</p>
              <p className="hint">Try asking: "What is Python?" or "How does RAG work?"</p>
            </div>
          )}
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`message ${msg.role} ${msg.isError ? 'error' : ''}`}
            >
              <div className="message-header">
                <span className="message-role">
                  {msg.role === 'user' ? '👤 You' : '🤖 Assistant'}
                </span>
                {msg.tokens_used && (
                  <span className="message-meta">
                    Tokens: {msg.tokens_used} | Model: {msg.model_used}
                  </span>
                )}
              </div>
              <div className="message-content">{msg.content}</div>
              {msg.reasoning_steps && msg.reasoning_steps.length > 0 && (
                <div className="reasoning-steps">
                  <strong>Reasoning Steps:</strong>
                  {msg.reasoning_steps.map((step, idx) => (
                    <div key={idx} className="reasoning-step">
                      <span className="step-number">{step.step_number}.</span>
                      <span className="step-description">{step.description}:</span>
                      <span className="step-result">{step.result}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
          {isLoading && (
            <div className="message assistant loading">
              <div className="message-content">
                <span className="typing-indicator">Thinking...</span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSendMessage} className="chat-input-form">
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            placeholder="Type your message here..."
            className="chat-input"
            disabled={isLoading}
          />
          <button
            type="submit"
            className="send-button"
            disabled={isLoading || !inputMessage.trim()}
          >
            {isLoading ? '⏳' : '📤'}
          </button>
        </form>
      </div>

      <div className="api-response-panel">
        <h3>📋 API Response</h3>
        <div className="response-content">
          {apiResponse ? (
            <pre>{JSON.stringify(apiResponse, null, 2)}</pre>
          ) : (
            <p className="no-response">No API response yet. Send a message to see the response.</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default ChatWindow

