from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class ChatMessage(BaseModel):
    """Individual chat message."""
    role: str = Field(..., description="Role of the message sender (user/assistant/system)")
    content: str = Field(..., description="Content of the message")
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., min_length=1, description="User message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    use_reasoning: bool = Field(True, description="Enable reasoning workflow")


class ReasoningStep(BaseModel):
    """Individual reasoning step."""
    step_number: int
    description: str
    result: str


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str = Field(..., description="Assistant's response")
    session_id: str = Field(..., description="Session ID for this conversation")
    reasoning_steps: Optional[List[ReasoningStep]] = Field(None, description="Reasoning workflow steps")
    tokens_used: Optional[int] = None
    model_used: str
    
    model_config = {
        "protected_namespaces": ()  # Allow 'model_' prefix in field names
    }


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime


class AddDocumentsRequest(BaseModel):
    """Request model for adding documents to vector store."""
    texts: List[str] = Field(..., min_items=1, description="List of text documents to add")
    metadata: Optional[List[Dict]] = Field(None, description="Optional metadata for each document")


class SearchRequest(BaseModel):
    """Request model for searching vector store."""
    query: str = Field(..., min_length=1, description="Search query")
    k: int = Field(3, ge=1, le=20, description="Number of results to return")


class SearchResult(BaseModel):
    """Search result model."""
    text: str
    metadata: Dict
    score: float


class SearchResponse(BaseModel):
    """Response model for vector store search."""
    results: List[SearchResult]
    query: str
    total_results: int