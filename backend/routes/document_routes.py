"""
Document management routes
"""
import os
import json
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
                # Check if the PDF has any extractable text
                import pdfplumber
                try:
                    with pdfplumber.open(temp_file_path) as pdf:
                        total_text = ""
                        for page in pdf.pages:
                            page_text = page.extract_text() or ""
                            total_text += page_text
                        
                        if not total_text.strip():
                            raise HTTPException(
                                status_code=400, 
                                detail="PDF contains no extractable text. Please ensure the PDF has text content (not just images or scanned pages)."
                            )
                        else:
                            raise HTTPException(
                                status_code=400, 
                                detail="Failed to process PDF text into sections. The document may have an unusual format."
                            )
                except Exception as pdf_error:
                    raise HTTPException(
                        status_code=400, 
                        detail=f"Failed to extract text from PDF: {str(pdf_error)}"
                    )
            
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
            
            # Store document using Firebase-safe key (without .pdf extension for the key)
            success = FirebaseService.store_document(user_id, safe_filename, document_data)
            
            if not success:
                from config import is_firebase_initialized
                if not is_firebase_initialized():
                    raise HTTPException(
                        status_code=500, 
                        detail="Firebase not properly configured. Please check Firebase credentials and setup."
                    )
                else:
                    raise HTTPException(status_code=500, detail="Failed to store document data")
            
            return format_response(
                success=True,
                message="Document uploaded and processed successfully",
                data={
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
        logger.info(f"🔍 GET DOCUMENTS - User ID received: {user_id}")
        documents = FirebaseService.get_user_documents(user_id)
        logger.info(f"🔍 GET DOCUMENTS - Found {len(documents)} documents for user {user_id}")
        
        response_data = format_response(
            success=True,
            message="Documents retrieved successfully",
            data={"documents": documents}
        )
        
        logger.info(f"🔍 GET DOCUMENTS - Response keys: {list(response_data.keys())}")
        logger.info(f"🔍 GET DOCUMENTS - Data keys: {list(response_data.get('data', {}).keys())}")
        logger.info(f"🔍 GET DOCUMENTS - Documents count in response: {len(response_data.get('data', {}).get('documents', []))}")
        
        return response_data
        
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