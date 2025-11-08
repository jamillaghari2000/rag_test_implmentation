import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const queryAPI = {
  // Send a query
  query: async (query) => {
    try {
      const response = await api.post('/query/', {
        query,
      })
      return response.data
    } catch (error) {
      console.error('Query API error:', error)
      throw error.response?.data || error.message
    }
  },
}

export default api
