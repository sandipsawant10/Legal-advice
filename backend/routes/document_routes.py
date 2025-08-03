"""
Document management routes
"""
import os
import logging
import tempfile
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import List
from models import DeleteDocumentRequest, APIResponse
from auth import verify_token, verify_user_access
from services.firebase_service import FirebaseService
from services.query_service import QueryService
from document_processor import process_document
from utils.helpers import sanitize_filename, validate_pdf_file, format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload_document", response_model=APIResponse)
async def upload_document(
    file: UploadFile = File(...),
    doc_name: str = Form(None),
    user_id: str = Depends(verify_token)
):
    """Upload and process a document"""
    try:
        # Validate file
        if not validate_pdf_file(file.filename):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Use custom doc_name if provided, otherwise use the uploaded filename
            if doc_name and doc_name.strip():
                safe_filename = sanitize_filename(doc_name.strip())
                # Ensure it has .pdf extension
                if not safe_filename.lower().endswith('.pdf'):
                    safe_filename += '.pdf'
            else:
                safe_filename = sanitize_filename(file.filename)
            
            # Process document
            sections = process_document(temp_file_path, is_pdf=True, user_id=user_id, doc_name=safe_filename)
            
            if not sections:
                raise HTTPException(status_code=400, detail="Failed to extract text from PDF")
            
            # Upload to Firebase Storage
            file_url = FirebaseService.upload_file_to_storage(
                temp_file_path, 
                user_id,
                safe_filename
            )
            
            # Store document data
            document_data = {
                "filename": safe_filename,
                "original_filename": file.filename,
                "file_url": file_url,
                "sections": sections,
                "upload_timestamp": FirebaseService.get_current_timestamp(),
                "user_id": user_id
            }
            
            doc_id = FirebaseService.store_document(user_id, safe_filename, document_data)
            
            return format_response(
                success=True,
                message="Document uploaded and processed successfully",
                data={
                    "document_id": doc_id,
                    "filename": safe_filename,
                    "sections_count": len(sections),
                    "file_url": file_url
                }
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except Exception as e:
        logger.error(f"Document upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.delete("/delete_document", response_model=APIResponse)
async def delete_document(
    request: DeleteDocumentRequest,
    user_id: str = Depends(verify_token)
):
    """Delete a document"""
    try:
        # Verify user access
        verify_user_access(user_id, request.user_id)
        
        # Delete from Firebase
        success = FirebaseService.delete_document(user_id, request.filename)
        
        if success:
            return format_response(
                success=True,
                message="Document deleted successfully",
                data={"filename": request.filename}
            )
        else:
            raise HTTPException(status_code=404, detail="Document not found")
            
    except Exception as e:
        logger.error(f"Document deletion error: {e}")
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")

@router.get("/documents", response_model=APIResponse)
async def get_documents(user_id: str = Depends(verify_token)):
    """Get user's documents"""
    try:
        documents = FirebaseService.get_user_documents(user_id)
        
        return format_response(
            success=True,
            message="Documents retrieved successfully",
            data={"documents": documents}
        )
        
    except Exception as e:
        logger.error(f"Get documents error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {str(e)}")

@router.get("/view_document/{filename}", response_model=APIResponse)
async def view_document(
    filename: str,
    user_id: str = Depends(verify_token)
):
    """View a specific document"""
    try:
        document = FirebaseService.get_document(user_id, filename)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return format_response(
            success=True,
            message="Document retrieved successfully",
            data={"document": document}
        )
        
    except Exception as e:
        logger.error(f"View document error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve document: {str(e)}")