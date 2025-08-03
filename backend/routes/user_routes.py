"""
User profile management routes
"""
import logging
from fastapi import APIRouter, HTTPException, Depends
from models import ProfileUpdate, APIResponse
from auth import verify_token, verify_user_access
from services.firebase_service import FirebaseService
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/profile", response_model=APIResponse)
async def get_profile(user_id: str = Depends(verify_token)):
    """Get user profile"""
    try:
        profile = FirebaseService.get_user_data(user_id)
        
        if not profile:
            raise HTTPException(status_code=404, detail="User profile not found")
        
        return format_response(
            success=True,
            message="Profile retrieved successfully",
            data={"profile": profile}
        )
        
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve profile: {str(e)}")

@router.put("/profile", response_model=APIResponse)
async def update_profile(
    profile_data: ProfileUpdate,
    user_id: str = Depends(verify_token)
):
    """Update user profile"""
    try:
        # Verify user access
        verify_user_access(user_id, profile_data.user_id)
        
        # Update profile
        success = FirebaseService.update_user_profile(user_id, profile_data.dict(exclude_unset=True))
        
        if success:
            return format_response(
                success=True,
                message="Profile updated successfully",
                data={"user_id": user_id}
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to update profile")
            
    except Exception as e:
        logger.error(f"Update profile error: {e}")
        raise HTTPException(status_code=500, detail=f"Profile update failed: {str(e)}")