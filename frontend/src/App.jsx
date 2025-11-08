import React from 'react'
import ChatWindow from './components/ChatWindow'
import './App.css'

function App() {
  return (
    <div className="App">
      <header className="app-header">
        <h1>🤖 RAG Chat System</h1>
        <p>Ask questions and get AI-powered responses with RAG</p>
      </header>
      <ChatWindow />
    </div>
  )
}

export default App

