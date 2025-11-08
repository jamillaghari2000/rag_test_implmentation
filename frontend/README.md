# RAG Chat Frontend

A simple React application for interacting with the RAG Chat System API.

## Features

- 💬 Chat interface with message history
- 🤖 AI-powered responses with RAG (Retrieval-Augmented Generation)
- 📊 Real-time API response display
- 🔄 Reasoning workflow toggle
- 💾 Session management
- 🎨 Modern, responsive UI

## Setup

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Make sure the FastAPI backend is running on `http://localhost:8000`

## Running the Application

### Development Mode

```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

## Usage

1. **Start a conversation**: Type a message in the input field and press Enter or click the send button
2. **Toggle Reasoning**: Check the "Use Reasoning" checkbox to enable step-by-step reasoning in responses
3. **View API Response**: The right panel shows the raw API response in JSON format
4. **Clear Chat**: Click "Clear Chat" to start a new conversation

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000/api/v1`

### Endpoints Used

- `POST /chat/` - Send chat messages
- `GET /chat/health` - Health check
- `POST /chat/vector/search` - Search vector store (can be extended)
- `POST /chat/vector/add` - Add documents (can be extended)

## Project Structure

```
frontend/
├── public/          # Static files
├── src/
│   ├── components/  # React components
│   │   └── ChatWindow.jsx
│   ├── services/    # API services
│   │   └── api.js
│   ├── App.jsx      # Main app component
│   ├── App.css      # App styles
│   ├── main.jsx     # Entry point
│   └── index.css    # Global styles
├── index.html       # HTML template
├── package.json     # Dependencies
├── vite.config.js   # Vite configuration
└── README.md        # This file
```

## Configuration

The API base URL is configured in `src/services/api.js`. To change it:

```javascript
const API_BASE_URL = 'http://localhost:8000/api/v1'
```

## Troubleshooting

### CORS Issues

If you encounter CORS errors, make sure:
1. The FastAPI backend is running
2. CORS is properly configured in the backend (it should be)
3. The API URL in `api.js` matches your backend URL

### Connection Errors

- Verify the backend is running: `curl http://localhost:8000/health`
- Check the browser console for detailed error messages
- Ensure the `.env` file in the backend has a valid `OPENAI_API_KEY`

## Technologies Used

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Axios** - HTTP client
- **CSS3** - Styling with modern features

