from fastapi import APIRouter, HTTPException
from app.models import QueryRequest, QueryResponse
from app.services.rag_service import RAGService

router = APIRouter(prefix="/query", tags=["query"])

# Singleton instance of RAG service
rag_service = RAGService()


@router.post("/", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Query endpoint - receives text, queries vector store, returns answer.
    
    Args:
        request: Query request with user question
        
    Returns:
        Query response with AI-generated answer
    """
    try:
        answer = rag_service.query(request.query)
        return QueryResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")