# API Usage Guide

## FastAPI Server

The server is running on `http://localhost:8000`

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

### 1. Health Check
```bash
GET /health
GET /api/v1/chat/health
```

### 2. Chat with RAG
```bash
POST /api/v1/chat/
Content-Type: application/json

{
  "message": "What is Python?",
  "session_id": "optional-session-id",
  "use_reasoning": true
}
```

### 3. Add Documents to Vector Store
```bash
POST /api/v1/chat/vector/add
Content-Type: application/json

{
  "texts": [
    "Your document text here",
    "Another document text"
  ],
  "metadata": [
    {"topic": "programming", "source": "docs"},
    {"topic": "ai", "source": "docs"}
  ]
}
```

### 4. Search Vector Store
```bash
POST /api/v1/chat/vector/search
Content-Type: application/json

{
  "query": "What is machine learning?",
  "k": 3
}
```

### 5. Get Conversation History
```bash
GET /api/v1/chat/history/{session_id}
```

### 6. Clear Conversation History
```bash
DELETE /api/v1/chat/history/{session_id}
```

## Example cURL Commands

### Test Chat Endpoint
```bash
curl -X POST "http://localhost:8000/api/v1/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is RAG?",
    "use_reasoning": false
  }'
```

### Add Documents
```bash
curl -X POST "http://localhost:8000/api/v1/chat/vector/add" \
  -H "Content-Type: application/json" \
  -d '{
    "texts": [
      "FastAPI is a modern web framework for building APIs with Python."
    ],
    "metadata": [
      {"topic": "web_framework", "source": "documentation"}
    ]
  }'
```

### Search Vector Store
```bash
curl -X POST "http://localhost:8000/api/v1/chat/vector/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is FastAPI?",
    "k": 3
  }'
```

## Configuration

The application uses environment variables from `.env` file:
- `OPENAI_API_KEY` - Required: Your OpenAI API key
- `MODEL_NAME` - Optional: Default is "gpt-4o-mini"
- `TEMPERATURE` - Optional: Default is 0.7
- `ENVIRONMENT` - Optional: Default is "development"

## Data Storage

- Vector store data is stored in: `data/vector_store/`
- The vector store is automatically loaded when the server starts
- Documents added via API are automatically saved to disk

