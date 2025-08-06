"""
Helper functions and utilities
"""
import re
import json
import base64
import logging
from typing import Dict, List, Any, Optional
from .constants import (
    AGE_PATTERNS, DURATION_PATTERNS, MEDICAL_TERMS, 
    INDIAN_CITIES, AMOUNT_PATTERNS
)

logger = logging.getLogger(__name__)

def extract_entities_from_query(query: str) -> Dict[str, Any]:
    """Extract key entities from the query using pattern matching"""
    entities = {}
    query_lower = query.lower()
    
    # Extract age
    for pattern in AGE_PATTERNS:
        match = re.search(pattern, query_lower)
        if match:
            entities['age'] = int(match.group(1))
            break
    
    # Extract gender
    if re.search(r'\b(male|man|m)\b', query_lower):
        entities['gender'] = 'male'
    elif re.search(r'\b(female|woman|f)\b', query_lower):
        entities['gender'] = 'female'
    
    # Extract medical procedures/conditions
    procedures = []
    for term in MEDICAL_TERMS:
        if term in query_lower:
            procedures.append(term)
    if procedures:
        entities['procedures'] = procedures
    
    # Extract locations (Indian cities)
    for city in INDIAN_CITIES:
        if city in query_lower:
            entities['location'] = city.title()
            break
    
    # Extract policy duration
    for pattern in DURATION_PATTERNS:
        match = re.search(pattern, query_lower)
        if match:
            entities['policy_duration_months'] = int(match.group(1))
            if 'year' in pattern:
                entities['policy_duration_months'] *= 12
            break
    
    return entities

def extract_amounts_from_text(text: str) -> List[float]:
    """Extract monetary amounts from text"""
    amounts = []
    text_lower = text.lower()
    
    for pattern in AMOUNT_PATTERNS:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            try:
                amount = float(match.replace(',', ''))
                amounts.append(amount)
            except:
                continue
    
    return amounts

def decode_jwt_payload(token: str) -> Optional[Dict[str, Any]]:
    """Decode JWT payload without verification (fallback method)"""
    try:
        # Split JWT and decode payload
        parts = token.split('.')
        if len(parts) < 2:
            return None
        
        # Add padding if needed
        payload = parts[1]
        payload += '=' * (4 - len(payload) % 4)
        
        # Decode the payload
        decoded_payload = base64.urlsafe_b64decode(payload)
        token_data = json.loads(decoded_payload)
        
        return token_data
    except Exception as e:
        logger.error(f"JWT decode error: {e}")
        return None

def get_user_id_from_token_data(token_data: Dict[str, Any]) -> Optional[str]:
    """Extract user ID from decoded token data"""
    if not token_data:
        return None
    
    return (token_data.get('user_id') or 
            token_data.get('uid') or 
            token_data.get('sub'))

def is_credential_error(error_str: str) -> bool:
    """Check if error is related to Firebase credentials"""
    credential_indicators = [
        "invalid_grant",
        "Invalid JWT Signature",
        "credential",
        "authentication",
        "kid",  # Firebase ID token has no "kid" claim
        "no \"kid\" claim",
        "invalid token format"
    ]
    
    error_lower = str(error_str).lower()
    return any(indicator.lower() in error_lower for indicator in credential_indicators)

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage and Firebase keys"""
    # Remove file extension for processing
    name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
    
    # Replace Firebase-forbidden characters: . # $ [ ] / and other unsafe characters
    # Keep alphanumeric characters, hyphens, and underscores
    safe_name = re.sub(r'[^a-zA-Z0-9\-_]', '_', name)
    
    # Remove multiple consecutive underscores
    safe_name = re.sub(r'_+', '_', safe_name)
    
    # Remove leading/trailing underscores
    safe_name = safe_name.strip('_')
    
    # Ensure the name is not empty
    if not safe_name:
        safe_name = "document"
    
    # Reconstruct with extension if it existed
    if ext:
        return f"{safe_name}.{ext}"
    else:
        return safe_name

def validate_pdf_file(filename: str) -> bool:
    """Validate if file is a PDF"""
    return filename.lower().endswith('.pdf')

def format_response_message(message: str, user_id: str = None, **kwargs) -> Dict[str, Any]:
    """Format standardized API response"""
    response = {"message": message}
    
    if user_id:
        response["user_id"] = user_id
    
    if kwargs:
        response.update(kwargs)
    
    return response

def format_response(success: bool = True, message: str = "", data: Optional[Dict[str, Any]] = None, user_id: Optional[str] = None) -> Dict[str, Any]:
    """Format standardized API response matching APIResponse model"""
    response = {
        "message": message,
        "user_id": user_id,
        "data": data
    }
    
    return response