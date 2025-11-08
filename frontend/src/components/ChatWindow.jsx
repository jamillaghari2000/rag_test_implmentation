import React, { useState, useRef, useEffect } from 'react'
import { queryAPI } from '../services/api'
import './ChatWindow.css'

const ChatWindow = () => {
  const [messages, setMessages] = useState([])
  const [inputQuery, setInputQuery] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendQuery = async (e) => {
    e.preventDefault()
    if (!inputQuery.trim() || isLoading) return

    const userQuery = inputQuery.trim()
    setInputQuery('')
    setIsLoading(true)

    // Add user query to messages
    const newUserMessage = {
      role: 'user',
      content: userQuery,
    }
    setMessages((prev) => [...prev, newUserMessage])

    try {
      // Call API
      const response = await queryAPI.query(userQuery)

      // Add assistant response to messages
      const assistantMessage = {
        role: 'assistant',
        content: response.answer,
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: `Error: ${error.detail || error.message || 'Failed to get response'}`,
        isError: true,
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleClearChat = () => {
    setMessages([])
  }

  return (
    <div className="chat-container">
      <div className="chat-window">
        <div className="chat-header">
          <h2>RAG Query</h2>
          <button onClick={handleClearChat} className="clear-btn">
            Clear
          </button>
        </div>

        <div className="messages-container">
          {messages.length === 0 && (
            <div className="welcome-message">
              <p>👋 Ask a question to get an AI-powered answer!</p>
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
              </div>
              <div className="message-content">{msg.content}</div>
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

        <form onSubmit={handleSendQuery} className="chat-input-form">
          <input
            type="text"
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            placeholder="Type your question here..."
            className="chat-input"
            disabled={isLoading}
          />
          <button
            type="submit"
            className="send-button"
            disabled={isLoading || !inputQuery.trim()}
          >
            {isLoading ? '⏳' : '📤'}
          </button>
        </form>
      </div>
    </div>
  )
}

export default ChatWindow
