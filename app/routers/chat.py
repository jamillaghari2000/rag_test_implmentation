from fastapi import APIRouter, HTTPException, Depends
from typing import List
from datetime import datetime
import os

from app.models import (
    ChatRequest, 
    ChatResponse, 
    ChatMessage, 
    HealthResponse,
    AddDocumentsRequest,
    SearchRequest,
    SearchResponse,
    SearchResult
)
from app.services.chat_service import ChatService
from app.config import get_settings

router = APIRouter(prefix="/chat", tags=["chat"])

# Singleton instance of chat service
chat_service = ChatService()


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint with optional reasoning workflow.
    
    Args:
        request: Chat request with message and optional session_id
        
    Returns:
        Chat response with answer, reasoning steps, and session info
    """
    try:
        if request.use_reasoning:
            response, session_id, reasoning_steps, tokens = await chat_service.chat_with_reasoning(
                message=request.message,
                session_id=request.session_id
            )
            
            return ChatResponse(
                response=response,
                session_id=session_id,
                reasoning_steps=reasoning_steps,
                tokens_used=tokens,
                model_used=get_settings().model_name
            )
        else:
            response, session_id, tokens = await chat_service.chat_simple(
                message=request.message,
                session_id=request.session_id
            )
            
            return ChatResponse(
                response=response,
                session_id=session_id,
                reasoning_steps=None,
                tokens_used=tokens,
                model_used=get_settings().model_name
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@router.get("/history/{session_id}", response_model=List[ChatMessage])
async def get_history(session_id: str):
    """
    Get conversation history for a session.
    
    Args:
        session_id: Session ID to retrieve history for
        
    Returns:
        List of chat messages
    """
    history = chat_service.get_conversation_history(session_id)
    if not history:
        raise HTTPException(status_code=404, detail="Session not found")
    return history


@router.delete("/history/{session_id}")
async def clear_history(session_id: str):
    """
    Clear conversation history for a session.
    
    Args:
        session_id: Session ID to clear
        
    Returns:
        Success message
    """
    success = chat_service.clear_conversation(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Conversation history cleared", "session_id": session_id}


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        API health status
    """
    settings = get_settings()

    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        timestamp=datetime.now()
    )


@router.post("/vector/add", response_model=dict)
async def add_documents(request: AddDocumentsRequest):
    """
    Add documents to the vector store.
    
    Args:
        request: Documents and optional metadata to add
        
    Returns:
        Success message with count of added documents
    """
    try:
        metadata = request.metadata if request.metadata else [{}] * len(request.texts)
        chat_service.vector_store.add_documents(request.texts, metadata)
        
        # Save vector store after adding documents
        os.makedirs("data/vector_store", exist_ok=True)
        chat_service.vector_store.save("data/vector_store")
        
        return {
            "message": "Documents added successfully",
            "count": len(request.texts),
            "total_documents": len(chat_service.vector_store.documents)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to add documents: {str(e)}")


@router.post("/vector/search", response_model=SearchResponse)
async def search_vector_store(request: SearchRequest):
    """
    Search the vector store for similar documents.
    
    Args:
        request: Search query and parameters
        
    Returns:
        Search results with similarity scores
    """
    try:
        results = chat_service.vector_store.search(request.query, k=request.k)
        
        search_results = [
            SearchResult(
                text=result["document"]["text"],
                metadata=result["document"].get("metadata", {}),
                score=result["score"]
            )
            for result in results
        ]
        
        return SearchResponse(
            results=search_results,
            query=request.query,
            total_results=len(search_results)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")