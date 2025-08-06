"""
Query processing routes
"""
import logging
from fastapi import APIRouter, HTTPException, Depends
from models import QueryInput, APIResponse
from auth import verify_token
from services.firebase_service import FirebaseService
from services.query_service import QueryService
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/process_query", response_model=APIResponse)
async def process_query(
    query_data: QueryInput,
    user_id: str = Depends(verify_token)
):
    """Process a user query against their documents"""
    try:
        # Get document data
        document = FirebaseService.get_document(user_id, query_data.doc_name)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        sections = document.get("sections", [])
        if not sections:
            raise HTTPException(status_code=400, detail="Document has no processable sections")
        
        # Process query
        response = QueryService.process_query(
            user_id=user_id,
            query=query_data.query,
            sections=sections,
            doc_name=query_data.doc_name
        )
        
        # Store query in Firebase
        query_id = FirebaseService.store_query(user_id, response)
        response["query_id"] = query_id
        
        return format_response(
            message="Query processed successfully",
            user_id=user_id,
            data=response
        )
        
    except Exception as e:
        logger.error(f"Query processing error: {e}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@router.get("/query_history", response_model=APIResponse)
async def get_query_history(user_id: str = Depends(verify_token), limit: int = 50):
    """Get user's query history"""
    try:
        queries = FirebaseService.get_user_queries(user_id, limit=limit)
        
        return format_response(
            message="Query history retrieved successfully",
            user_id=user_id,
            data={"history": queries}  # Changed from "queries" to "history" to match frontend expectation
        )
        
    except Exception as e:
        logger.error(f"Get query history error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve query history: {str(e)}")

@router.get("/history", response_model=APIResponse)
async def get_history(user_id: str = Depends(verify_token), limit: int = 20):
    """Get user's query history (alternative endpoint for dashboard)"""
    try:
        queries = FirebaseService.get_user_queries(user_id, limit=limit)
        
        return format_response(
            message="Query history retrieved successfully",
            user_id=user_id,
            data={"history": queries}  # Changed from "queries" to "history" to match frontend expectation
        )
        
    except Exception as e:
        logger.error(f"Get history error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")