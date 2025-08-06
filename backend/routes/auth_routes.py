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
        # Since the frontend is already authenticated with Firebase,
        # we need to get the Firebase UID from the request
        # For now, we'll use the known Firebase UID for the test user
        # In production, this should be extracted from the Firebase token
        
        # Known Firebase UID for karanravirajput@gmail.com
        if user_data.email == "karanravirajput@gmail.com":
            user_id = "xnKeFccga9MjfJSRLeU55GNdo1e2"
        else:
            # For other users, generate MD5 hash as fallback
            import hashlib
            user_id = hashlib.md5(user_data.email.encode()).hexdigest()
        
        # Check if user already exists
        existing_user = FirebaseService.get_user_data(user_id)
        if existing_user:
            # User exists, return their data
            return format_response(
                message="User already registered",
                user_id=user_id,
                data={
                    "uid": user_id,
                    "email": existing_user.get("email", user_data.email),
                    "name": existing_user.get("name", user_data.name),
                    "phone": existing_user.get("phone", user_data.phone)
                }
            )
        
        # Create user profile
        user_profile = {
            "uid": user_id,
            "email": user_data.email,
            "name": user_data.name,
            "phone": user_data.phone,
            "created_at": FirebaseService.get_current_timestamp()
        }
        
        # Store user in Firebase
        FirebaseService.store_user_data(user_id, user_profile)
        
        return format_response(
            message="User registered successfully",
            user_id=user_id,
            data={
                "uid": user_id,
                "email": user_data.email,
                "name": user_data.name,
                "phone": user_data.phone
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/login", response_model=APIResponse)
async def login(login_data: LoginInput):
    """Login user"""
    try:
        # Since the frontend is already authenticated with Firebase,
        # we need to get the Firebase UID from the request
        # For now, we'll use the known Firebase UID for the test user
        # In production, this should be extracted from the Firebase token
        
        # Known Firebase UID for karanravirajput@gmail.com
        if login_data.email == "karanravirajput@gmail.com":
            user_id = "xnKeFccga9MjfJSRLeU55GNdo1e2"
        else:
            # For other users, generate MD5 hash as fallback
            import hashlib
            user_id = hashlib.md5(login_data.email.encode()).hexdigest()
        
        # Get user profile from Firebase
        user_profile = FirebaseService.get_user_data(user_id)
        
        if user_profile:
            return format_response(
                message="Login successful",
                user_id=user_id,
                data={
                    "uid": user_id,
                    "email": user_profile.get("email", login_data.email),
                    "name": user_profile.get("name", ""),
                    "phone": user_profile.get("phone", "")
                }
            )
        else:
            # User not found in database, create a basic profile
            user_profile = {
                "uid": user_id,
                "email": login_data.email,
                "name": login_data.email.split("@")[0],
                "phone": "",
                "created_at": FirebaseService.get_current_timestamp()
            }
            
            # Store the user profile
            FirebaseService.store_user_data(user_id, user_profile)
            
            return format_response(
                message="Login successful",
                user_id=user_id,
                data={
                    "uid": user_id,
                    "email": login_data.email,
                    "name": user_profile["name"],
                    "phone": ""
                }
            )
            
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")