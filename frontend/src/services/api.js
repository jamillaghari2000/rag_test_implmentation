import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const chatAPI = {
  // Send a chat message
  sendMessage: async (message, sessionId = null, useReasoning = false) => {
    try {
      const response = await api.post('/chat/', {
        message,
        session_id: sessionId,
        use_reasoning: useReasoning,
      })
      return response.data
    } catch (error) {
      console.error('Chat API error:', error)
      throw error.response?.data || error.message
    }
  },

  // Search vector store
  searchVectorStore: async (query, k = 3) => {
    try {
      const response = await api.post('/chat/vector/search', {
        query,
        k,
      })
      return response.data
    } catch (error) {
      console.error('Vector search error:', error)
      throw error.response?.data || error.message
    }
  },

  // Add documents to vector store
  addDocuments: async (texts, metadata = null) => {
    try {
      const response = await api.post('/chat/vector/add', {
        texts,
        metadata,
      })
      return response.data
    } catch (error) {
      console.error('Add documents error:', error)
      throw error.response?.data || error.message
    }
  },

  // Get conversation history
  getHistory: async (sessionId) => {
    try {
      const response = await api.get(`/chat/history/${sessionId}`)
      return response.data
    } catch (error) {
      console.error('Get history error:', error)
      throw error.response?.data || error.message
    }
  },

  // Health check
  healthCheck: async () => {
    try {
      const response = await api.get('/chat/health')
      return response.data
    } catch (error) {
      console.error('Health check error:', error)
      throw error.response?.data || error.message
    }
  },
}

export default api

