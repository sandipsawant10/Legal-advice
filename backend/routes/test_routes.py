"""
Simple test endpoint to debug authentication
"""
import logging
from fastapi import APIRouter, Depends
from auth import verify_token
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/test/auth")
async def test_auth(user_id: str = Depends(verify_token)):
    """Test endpoint to see what user ID is being authenticated"""
    logger.info(f"🔍 TEST AUTH - Authenticated user ID: {user_id}")
    
    return format_response(
        success=True,
        message="Authentication successful",
        user_id=user_id,
        data={"authenticated_user_id": user_id}
    )
