"""
Health check and system status routes
"""
import logging
from fastapi import APIRouter
from models import APIResponse
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health", response_model=APIResponse)
async def health_check():
    """Health check endpoint"""
    return format_response(
        message="Service is healthy",
        data={"status": "healthy", "service": "InsureBuddy API"}
    )

@router.get("/", response_model=APIResponse)
async def root():
    """Root endpoint"""
    return format_response(
        message="InsureBuddy API is running",
        data={"status": "healthy", "service": "InsureBuddy API", "version": "1.0.0"}
    )