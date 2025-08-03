"""
Authentication routes
"""
import logging
from fastapi import APIRouter, HTTPException, Depends
from models import RegisterInput, LoginInput, APIResponse
# from auth import get_user_from_token_fallback  # Not needed for email/password auth
from services.firebase_service import FirebaseService
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/register", response_model=APIResponse)
async def register(user_data: RegisterInput):
    """Register a new user"""
    try:
        # For testing purposes, create a mock user ID based on email
        import hashlib
        user_id = hashlib.md5(user_data.email.encode()).hexdigest()
        
        # Store user data in Firebase
        user_profile = {
            "uid": user_id,
            "email": user_data.email,
            "name": user_data.name,
            "phone": user_data.phone,
            "password": user_data.password,  # In production, this should be hashed
            "created_at": FirebaseService.get_current_timestamp()
        }
        
        success = FirebaseService.store_user_data(user_id, user_profile)
        
        if success:
            return format_response(
                message="User registered successfully",
                user_id=user_id,
                data={"uid": user_id, "email": user_data.email}
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to store user data")
            
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/login", response_model=APIResponse)
async def login(login_data: LoginInput):
    """Login user"""
    try:
        # For testing purposes, create a mock user ID based on email
        import hashlib
        user_id = hashlib.md5(login_data.email.encode()).hexdigest()
        
        # Get user profile from Firebase
        user_profile = FirebaseService.get_user_data(user_id)
        
        if user_profile:
            # Verify password (in production, use proper password hashing)
            if login_data.password and user_profile.get("password") != login_data.password:
                raise HTTPException(status_code=401, detail="Invalid credentials")
            
            return format_response(
                message="Login successful",
                user_id=user_id,
                data={
                    "uid": user_id,
                    "email": user_profile.get("email", ""),
                    "name": user_profile.get("name", ""),
                    "phone": user_profile.get("phone", "")
                }
            )
        else:
            # User not found in database, might need to register
            return format_response(
                message="User not found. Please register first.",
                user_id=user_id,
                data={"uid": user_id, "email": login_data.email}
            )
            
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")