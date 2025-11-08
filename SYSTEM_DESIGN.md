# System Design Documentation

This document explains the purpose and functionality of each file in the RAG (Retrieval-Augmented Generation) Chat System. The system is a full-stack application that combines a FastAPI backend with a React frontend to provide an AI-powered chatbot with vector search capabilities.

---

## Table of Contents

1. [Backend Files](#backend-files)
2. [Frontend Files](#frontend-files)
3. [Data Storage](#data-storage)
4. [Scripts and Utilities](#scripts-and-utilities)
5. [Configuration Files](#configuration-files)
6. [System Architecture Overview](#system-architecture-overview)

---

## Backend Files

### Main Application Entry Point

#### `main.py`
**Purpose:** This is the main entry point for the FastAPI backend server. It initializes the FastAPI application, configures CORS (Cross-Origin Resource Sharing) to allow the frontend to communicate with the backend, and registers all API routes. When you run the server, this file starts the application on port 8000 and makes all the API endpoints available.

**Key Responsibilities:**
- Creates the FastAPI application instance with title, version, and description
- Configures CORS middleware to allow requests from any origin (useful for development)
- Includes the chat router to make all chat-related endpoints available
- Provides root and health check endpoints for basic server status
- Runs the server using Uvicorn when executed directly

---

### Configuration

#### `app/config.py`
**Purpose:** This file manages all application settings and configuration values. It uses Pydantic settings to load configuration from environment variables (like API keys) and provides default values for settings that aren't specified. The settings are cached so they're only loaded once, improving performance.

**Key Responsibilities:**
- Loads OpenAI API key from environment variables (required)
- Sets default values for model configuration (model name, temperature, max tokens)
- Defines API metadata (title, version, prefix)
- Manages environment settings (development/production)
- Provides a cached getter function to access settings throughout the application

**Important Settings:**
- `openai_api_key`: Your OpenAI API key (must be set in `.env` file)
- `model_name`: Which OpenAI model to use (default: "gpt-4o-mini")
- `temperature`: Controls randomness in responses (default: 0.7)
- `api_prefix`: URL prefix for all API routes (default: "/api/v1")

---

### Data Models

#### `app/models.py`
**Purpose:** This file defines all the data structures (models) used for API requests and responses. It uses Pydantic to validate data and ensure that incoming requests have the correct format and required fields. These models act as contracts between the frontend and backend, ensuring data consistency.

**Key Models:**
- **ChatMessage**: Represents a single message in a conversation (user or assistant)
- **ChatRequest**: The structure for chat API requests (message, session_id, use_reasoning flag)
- **ChatResponse**: The structure for chat API responses (response text, session_id, reasoning steps, token usage)
- **ReasoningStep**: Individual steps in the reasoning workflow (step number, description, result)
- **HealthResponse**: Response structure for health check endpoints
- **AddDocumentsRequest**: Request structure for adding documents to the vector store
- **SearchRequest**: Request structure for searching the vector store
- **SearchResult**: Individual search result with text, metadata, and similarity score
- **SearchResponse**: Complete search response with all results

---

### API Routes

#### `app/routers/chat.py`
**Purpose:** This file contains all the API endpoints (routes) for the chat functionality. It defines the HTTP endpoints that the frontend calls to interact with the backend. Each endpoint handles a specific operation like sending a message, getting conversation history, or managing the vector store.

**Key Endpoints:**
- **POST `/chat/`**: Main chat endpoint that processes user messages and returns AI responses. Supports both simple chat and reasoning workflows.
- **GET `/chat/history/{session_id}`**: Retrieves the conversation history for a specific session
- **DELETE `/chat/history/{session_id}`**: Clears the conversation history for a session
- **GET `/chat/health`**: Health check endpoint to verify the API is running
- **POST `/chat/vector/add`**: Adds documents to the vector store for RAG functionality
- **POST `/chat/vector/search`**: Searches the vector store for similar documents

**How It Works:**
- Each endpoint receives HTTP requests, validates the data using the models, calls the appropriate service method, and returns a formatted response
- Error handling ensures that if something goes wrong, a proper error message is returned to the client
- The chat service is initialized as a singleton (one instance shared across all requests)

---

### Business Logic Services

#### `app/services/chat_service.py`
**Purpose:** This is the core business logic file that handles all chat interactions. It manages conversations, integrates with OpenAI's language models, implements RAG (Retrieval-Augmented Generation) by searching the vector store, and maintains conversation history. This is where the actual AI processing happens.

**Key Responsibilities:**
- **Initialization**: Sets up the OpenAI language model, loads the vector store from disk, and prepares conversation storage
- **Chat with Reasoning**: Processes messages with a step-by-step reasoning workflow that breaks down the AI's thinking process
- **Simple Chat**: Processes messages without the reasoning workflow for faster, simpler responses
- **RAG Integration**: When a user asks a question, it searches the vector store for relevant context and includes that context in the prompt to the AI
- **Conversation Management**: Maintains separate conversation histories for different sessions (identified by session_id)
- **Context Retrieval**: Searches the vector store for relevant documents based on the user's query and includes them in the AI's context

**How RAG Works:**
1. User sends a message
2. The service searches the vector store for documents similar to the user's query
3. The most relevant documents are retrieved
4. These documents are added to the prompt as context
5. The AI model generates a response using both the context and its general knowledge
6. The response is returned to the user

---

#### `app/services/vertor_store.py`
**Purpose:** This file implements the vector store functionality, which is the core of the RAG system. It converts text documents into numerical vectors (embeddings) and stores them in a FAISS index for fast similarity search. When you search for similar documents, it finds the closest matches based on semantic meaning rather than exact text matching.

**Key Responsibilities:**
- **Document Embedding**: Converts text documents into numerical vectors using a sentence transformer model (all-MiniLM-L6-v2)
- **Vector Storage**: Stores embeddings in a FAISS index for efficient similarity search
- **Document Management**: Maintains a list of documents with their text and metadata
- **Similarity Search**: Searches for documents similar to a query by comparing vector distances
- **Persistence**: Saves and loads the vector store to/from disk so data persists between server restarts

**How Vector Search Works:**
1. Documents are converted to embeddings (384-dimensional vectors)
2. Embeddings are stored in a FAISS index
3. When searching, the query is also converted to an embedding
4. FAISS finds the closest document embeddings using L2 distance
5. Returns the most similar documents with similarity scores

**Note:** The filename has a typo ("vertor" instead of "vector"), but the functionality is correct.

---

## Frontend Files

### Main Application

#### `frontend/src/App.jsx`
**Purpose:** This is the root React component that sets up the main application structure. It renders the header with the application title and the main chat window component. This is the top-level component that gets rendered when the React app loads.

**Key Responsibilities:**
- Provides the main application layout
- Renders the application header with title and description
- Includes the ChatWindow component which contains all the chat functionality
- Applies global CSS styles

---

### Chat Interface

#### `frontend/src/components/ChatWindow.jsx`
**Purpose:** This is the main chat interface component that users interact with. It manages the chat UI, handles user input, displays messages, and communicates with the backend API. It provides a complete chat experience with features like reasoning step display, token usage tracking, and session management.

**Key Responsibilities:**
- **Message Display**: Shows all messages in the conversation (user and assistant messages)
- **Input Handling**: Manages the message input field and sends messages to the backend
- **State Management**: Tracks messages, loading state, session ID, and reasoning toggle
- **API Integration**: Calls the backend API to send messages and receive responses
- **Reasoning Display**: Shows reasoning steps when the reasoning workflow is enabled
- **Session Management**: Maintains conversation sessions across multiple messages
- **Error Handling**: Displays error messages if API calls fail
- **Auto-scrolling**: Automatically scrolls to the latest message
- **API Response Panel**: Shows the raw JSON response from the API for debugging

**User Features:**
- Toggle for enabling/disabling reasoning workflow
- Clear chat button to start a new conversation
- Loading indicator while waiting for responses
- Display of token usage and model information
- Visual distinction between user and assistant messages

---

### API Communication

#### `frontend/src/services/api.js`
**Purpose:** This file handles all communication between the frontend and backend API. It sets up an Axios HTTP client with the correct base URL and provides convenient functions for each API endpoint. This centralizes all API calls and makes it easy to update the API URL if needed.

**Key Functions:**
- **sendMessage**: Sends a chat message to the backend and receives the AI response
- **searchVectorStore**: Searches the vector store for similar documents
- **addDocuments**: Adds new documents to the vector store
- **getHistory**: Retrieves conversation history for a session
- **healthCheck**: Checks if the backend API is running

**How It Works:**
- Creates an Axios instance configured to communicate with `http://localhost:8000/api/v1`
- Each function makes an HTTP request to the corresponding backend endpoint
- Handles errors and returns them in a consistent format
- All functions are async and return promises

---

### Styling

#### `frontend/src/App.css`
**Purpose:** Contains CSS styles for the main App component, including header styling and overall application layout.

#### `frontend/src/components/ChatWindow.css`
**Purpose:** Contains all the CSS styles for the chat window component, including message bubbles, input field, buttons, reasoning steps display, and the API response panel. This makes the chat interface look polished and user-friendly.

#### `frontend/src/index.css`
**Purpose:** Contains global CSS styles that apply to the entire application, such as body styles, font settings, and base element styling.

---

### Frontend Configuration

#### `frontend/vite.config.js`
**Purpose:** Configuration file for Vite, the build tool used for the React frontend. It configures how the frontend is built and served during development.

#### `frontend/package.json`
**Purpose:** Defines the frontend project dependencies and scripts. Lists all npm packages needed (React, Axios, Vite) and provides commands like `npm run dev` to start the development server.

#### `frontend/index.html` and `frontend/index-standalone.html`
**Purpose:** HTML entry points for the React application. The main `index.html` is used during development, while `index-standalone.html` might be a standalone version for deployment.

#### `frontend/src/main.jsx`
**Purpose:** The entry point for the React application. It renders the App component into the HTML page and sets up the React application.

---

## Data Storage

### Vector Store Files

#### `data/vector_store/faiss.index`
**Purpose:** This is a binary file that stores the FAISS vector index. It contains all the document embeddings in an optimized format for fast similarity search. This file is created when documents are added to the vector store and is loaded when the server starts.

#### `data/vector_store/documents.json`
**Purpose:** This JSON file stores all the document texts and their associated metadata. It works together with the FAISS index - the index contains the vectors, and this file contains the actual text and metadata that correspond to those vectors. When you search and get results, the system uses the index to find similar vectors, then looks up the corresponding text in this JSON file.

**Structure:**
- Array of document objects
- Each document has: `text` (the document content) and `metadata` (optional information like topic, source, etc.)

---

## Scripts and Utilities

#### `scripts/add_and_query_data.py`
**Purpose:** This is a utility script that helps you populate the vector store with sample data and test the search functionality. It's useful for initial setup and testing. You can run this script to add example documents about programming, AI, and related topics, then test queries to see how the vector search works.

**What It Does:**
1. Initializes a new vector store
2. Adds 10 sample documents about various topics (Python, FastAPI, RAG, etc.)
3. Saves the vector store to disk
4. Tests several queries to demonstrate the search functionality
5. Displays search results with similarity scores

**Usage:** Run this script from the project root to populate the vector store with sample data before using the chat system.

---

## Configuration Files

#### `requirements.txt`
**Purpose:** Lists all Python packages required for the backend to run. When you set up the project, you install these packages using `pip install -r requirements.txt`. This ensures everyone has the same dependencies.

**Key Dependencies:**
- **fastapi**: Web framework for building the API
- **uvicorn**: ASGI server to run FastAPI
- **langchain**: Framework for building LLM applications
- **langchain-openai**: OpenAI integration for LangChain
- **openai**: Official OpenAI Python client
- **pydantic**: Data validation library
- **faiss-cpu**: Vector similarity search library
- **sentence-transformers**: Library for generating text embeddings

#### `.env` (not in repository, but required)
**Purpose:** Environment variables file that stores sensitive configuration like API keys. This file should be created locally and should contain:
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `MODEL_NAME`: Optional, defaults to "gpt-4o-mini"
- `TEMPERATURE`: Optional, defaults to 0.7

**Note:** This file should never be committed to version control for security reasons.

---

## System Architecture Overview

### How Everything Works Together

1. **User Interaction Flow:**
   - User types a message in the React frontend (`ChatWindow.jsx`)
   - Frontend sends HTTP request to backend via `api.js`
   - Request arrives at FastAPI router (`chat.py`)
   - Router validates request using models (`models.py`)
   - Router calls chat service (`chat_service.py`)
   - Chat service searches vector store (`vertor_store.py`) for relevant context
   - Chat service sends enhanced prompt to OpenAI API
   - Response flows back through the same path to the user

2. **RAG (Retrieval-Augmented Generation) Flow:**
   - User asks a question
   - System converts question to embedding vector
   - Searches FAISS index for similar document vectors
   - Retrieves top matching documents from `documents.json`
   - Includes document text as context in the prompt to OpenAI
   - AI generates answer using both the retrieved context and its training data

3. **Data Persistence:**
   - Vector store (FAISS index + documents.json) is saved to disk
   - Loaded automatically when server starts
   - New documents added via API are automatically saved
   - Conversation history is stored in memory (lost on server restart)

4. **Session Management:**
   - Each conversation has a unique session_id
   - Session ID is generated on first message or can be provided by client
   - Conversation history is maintained per session
   - History can be retrieved or cleared via API endpoints

### Key Design Patterns

- **Separation of Concerns**: Routes handle HTTP, services handle business logic, models handle data validation
- **Singleton Pattern**: Chat service is instantiated once and shared across requests
- **Dependency Injection**: Settings and services are injected where needed
- **RESTful API**: Endpoints follow REST conventions
- **Component-Based Frontend**: React components are modular and reusable

---

## File Organization Summary

```
example RAG system/
├── main.py                    # Backend entry point
├── requirements.txt           # Python dependencies
├── app/
│   ├── config.py             # Application settings
│   ├── models.py             # Data models/structures
│   ├── routers/
│   │   └── chat.py           # API endpoints
│   └── services/
│       ├── chat_service.py   # Core chat logic
│       └── vertor_store.py   # Vector search implementation
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # Main React component
│   │   ├── main.jsx          # React entry point
│   │   ├── components/
│   │   │   └── ChatWindow.jsx # Chat UI component
│   │   └── services/
│   │       └── api.js        # API communication
│   └── package.json          # Frontend dependencies
├── data/
│   └── vector_store/
│       ├── faiss.index       # Vector index (binary)
│       └── documents.json    # Document storage (JSON)
└── scripts/
    └── add_and_query_data.py # Utility script
```

---

## Conclusion

This RAG Chat System is a complete full-stack application that demonstrates how to build an AI-powered chatbot with retrieval-augmented generation. The backend handles AI processing and vector search, while the frontend provides an intuitive chat interface. Each file has a specific purpose, and together they create a functional system that can answer questions using both a knowledge base (vector store) and general AI knowledge.

