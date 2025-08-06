"""
Authentication utilities and middleware
"""
import logging
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from firebase_admin import auth
from config import is_firebase_initialized
from utils.helpers import decode_jwt_payload, get_user_id_from_token_data, is_credential_error

logger = logging.getLogger(__name__)
security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Verify Firebase ID token and return user ID
    Falls back to JWT payload decoding if Firebase Admin SDK fails
    """
    try:
        logger.info(f"🔍 AUTH - Received token for verification, length: {len(credentials.credentials) if credentials.credentials else 0}")
        
        if is_firebase_initialized():
            try:
                # Try Firebase Admin SDK verification first
                decoded_token = auth.verify_id_token(
                    credentials.credentials, 
                    check_revoked=False, 
                    clock_skew_seconds=60
                )
                user_id = decoded_token["uid"]
                logger.info(f"🔍 AUTH - Firebase Admin SDK returned user ID: {user_id}")
                logger.info(f"🔍 AUTH - Token email: {decoded_token.get('email', 'No email')}")
                return user_id
            except Exception as firebase_error:
                logger.warning(f"Firebase Admin SDK verification failed: {firebase_error}")
                
                # Check if it's a credential error
                if is_credential_error(str(firebase_error)):
                    logger.info("Using fallback authentication due to credential issues")
                else:
                    # Re-raise non-credential errors
                    raise firebase_error
        
        # Fallback: decode JWT payload without verification
        logger.info("Using fallback JWT decoding")
        token_data = decode_jwt_payload(credentials.credentials)
        
        if not token_data:
            raise HTTPException(status_code=401, detail="Invalid token format")
        
        user_id = get_user_id_from_token_data(token_data)
        logger.info(f"🔍 AUTH - Fallback method returned user ID: {user_id}")
        logger.info(f"🔍 AUTH - Token email from fallback: {token_data.get('email', 'No email')}")
        
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token: no user ID found")
        
        return user_id
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Token verification error: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid authentication token")

async def verify_user_access(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Verify token and ensure the user can only access their own data
    """
    token_user_id = await verify_token(credentials)
    
    if token_user_id != user_id:
        raise HTTPException(status_code=403, detail="Unauthorized access to user data")
    
    return token_user_id

def get_user_from_token_fallback(token: str) -> dict:
    """
    Extract user information from token using fallback method
    Used for registration and login endpoints
    """
    try:
        token_data = decode_jwt_payload(token)
        
        if not token_data:
            raise HTTPException(status_code=401, detail="Invalid token format")
        
        user_id = get_user_id_from_token_data(token_data)
        email = token_data.get("email")
        
        if not user_id or not email:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        
        return {
            "user_id": user_id,
            "email": email,
            "name": email.split("@")[0]  # Use email prefix as name fallback
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fallback token parsing failed: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid authentication token")