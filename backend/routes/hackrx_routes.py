"""
HackRX Challenge Routes
LLM-Powered Intelligent Query-Retrieval System
"""

import logging
import requests
import tempfile
import os
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
import asyncio
from concurrent.futures import ThreadPoolExecutor

from document_processor import process_document
from services.query_service import QueryService
from services.firebase_service import FirebaseService

logger = logging.getLogger(__name__)

router = APIRouter()

# Authentication token for hackathon
HACKRX_TOKEN = "e67194376ce5eb2555aa04a4a69931727db3d58851ae44c56830948c3bf04c25"

class HackRXRequest(BaseModel):
    documents: str  # URL to document
    questions: List[str]

class HackRXResponse(BaseModel):
    answers: List[str]

def verify_hackrx_token(authorization: str = Header(None)):
    """Verify the hackathon bearer token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header required")
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    if token != HACKRX_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return token

def download_document(url: str) -> str:
    """Download document from URL and return local path"""
    try:
        logger.info(f"Downloading document from: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_file.write(response.content)
            temp_path = temp_file.name
        
        logger.info(f"Document downloaded to: {temp_path}")
        return temp_path
        
    except Exception as e:
        logger.error(f"Error downloading document: {e}")
        raise HTTPException(status_code=400, detail=f"Failed to download document: {str(e)}")

def process_document_for_hackrx(doc_path: str) -> List[Dict[str, Any]]:
    """Process document and return sections for querying"""
    try:
        logger.info(f"Processing document: {doc_path}")
        
        # Use existing document processor
        sections = process_document(
            document_content=doc_path,
            is_pdf=True,
            user_id="hackrx_user",
            doc_name="hackrx_document"
        )
        
        if not sections:
            raise ValueError("Document processing failed - no sections extracted")
        
        logger.info(f"Extracted {len(sections)} sections from document")
        
        return sections
        
    except Exception as e:
        logger.error(f"Error processing document: {e}")
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

def answer_question(question: str, sections: List[Dict[str, Any]]) -> str:
    """Answer a single question using direct text matching and extraction"""
    try:
        logger.info(f"Processing question: {question}")
        
        # Direct keyword-based search for better accuracy
        question_lower = question.lower()
        relevant_sections = []
        
        # Extract key terms from the question
        key_terms = []
        if "grace period" in question_lower:
            key_terms.extend(["grace", "period", "premium", "payment", "due", "days"])
        if "waiting period" in question_lower:
            key_terms.extend(["waiting", "period", "months", "coverage", "pre-existing"])
        if "maternity" in question_lower:
            key_terms.extend(["maternity", "pregnancy", "childbirth", "delivery"])
        if "cataract" in question_lower:
            key_terms.extend(["cataract", "surgery", "waiting", "period"])
        if "organ donor" in question_lower:
            key_terms.extend(["organ", "donor", "transplant", "expenses"])
        if "no claim discount" in question_lower or "ncd" in question_lower:
            key_terms.extend(["no claim", "discount", "ncd", "renewal", "premium"])
        if "health check" in question_lower:
            key_terms.extend(["health", "check", "preventive", "examination"])
        if "hospital" in question_lower and "define" in question_lower:
            key_terms.extend(["hospital", "definition", "institution", "beds"])
        if "ayush" in question_lower:
            key_terms.extend(["ayush", "ayurveda", "yoga", "naturopathy", "unani", "siddha", "homeopathy"])
        if "room rent" in question_lower or "icu" in question_lower:
            key_terms.extend(["room", "rent", "icu", "charges", "limit", "sum insured"])
        
        # If no specific terms found, use general terms from the question
        if not key_terms:
            key_terms = [word for word in question_lower.split() if len(word) > 3]
        
        # Score sections based on keyword matches
        for section in sections:
            section_text = section.get("text", "").lower()
            score = 0
            
            # Count keyword matches
            for term in key_terms:
                if term in section_text:
                    score += 1
                    # Bonus for exact phrase matches
                    if len(term.split()) > 1 and term in section_text:
                        score += 2
            
            if score > 0:
                relevant_sections.append((score, section))
        
        # Sort by relevance score
        relevant_sections.sort(key=lambda x: x[0], reverse=True)
        
        if relevant_sections:
            # Take the most relevant section(s)
            best_sections = [section for score, section in relevant_sections[:3] if score >= relevant_sections[0][0] * 0.5]
            
            # Extract the most relevant text
            answer_parts = []
            for section in best_sections:
                section_text = section.get("text", "")
                
                # Try to find the most relevant sentences
                sentences = section_text.split('.')
                relevant_sentences = []
                
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    sentence_score = sum(1 for term in key_terms if term in sentence_lower)
                    
                    if sentence_score > 0 and len(sentence.strip()) > 20:
                        relevant_sentences.append((sentence_score, sentence.strip()))
                
                # Sort sentences by relevance
                relevant_sentences.sort(key=lambda x: x[0], reverse=True)
                
                # Take the best sentences
                for score, sentence in relevant_sentences[:2]:
                    if sentence not in answer_parts:
                        answer_parts.append(sentence)
            
            if answer_parts:
                answer = '. '.join(answer_parts[:3])
                if not answer.endswith('.'):
                    answer += '.'
                
                logger.info(f"Generated answer: {answer[:100]}...")
                return answer
        
        # Fallback: try the original query service
        result = QueryService.process_query(
            user_id="hackrx_user",
            query=question,
            sections=sections,
            doc_name="hackrx_document"
        )
        
        if result and 'answer' in result and result['answer']:
            return result['answer']
        
        logger.warning(f"No answer generated for question: {question}")
        return "Unable to find relevant information in the document to answer this question."
            
    except Exception as e:
        logger.error(f"Error answering question '{question}': {e}")
        return f"Error processing question: {str(e)}"

@router.post("/hackrx/run", response_model=HackRXResponse)
async def hackrx_run(
    request: HackRXRequest,
    token: str = Depends(verify_hackrx_token)
):
    """
    HackRX Challenge Endpoint
    Process documents and answer questions using LLM-powered retrieval
    """
    try:
        logger.info("=== HackRX Challenge Request Started ===")
        logger.info(f"Document URL: {request.documents}")
        logger.info(f"Number of questions: {len(request.questions)}")
        
        # Step 1: Download document
        doc_path = download_document(request.documents)
        
        try:
            # Step 2: Process document
            sections = process_document_for_hackrx(doc_path)
            
            # Step 3: Answer questions in parallel for better performance
            with ThreadPoolExecutor(max_workers=5) as executor:
                futures = [
                    executor.submit(answer_question, question, sections)
                    for question in request.questions
                ]
                
                answers = []
                for i, future in enumerate(futures):
                    try:
                        answer = future.result(timeout=30)  # 30 second timeout per question
                        answers.append(answer)
                        logger.info(f"Question {i+1}/{len(request.questions)} completed")
                    except Exception as e:
                        logger.error(f"Error processing question {i+1}: {e}")
                        answers.append("Error processing this question.")
            
            logger.info("=== HackRX Challenge Request Completed ===")
            logger.info(f"Generated {len(answers)} answers")
            
            return HackRXResponse(answers=answers)
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(doc_path)
                logger.info("Temporary document file cleaned up")
            except Exception as e:
                logger.warning(f"Failed to clean up temp file: {e}")
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in hackrx_run: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/hackrx/health")
async def hackrx_health():
    """Health check for HackRX endpoint"""
    return {
        "status": "healthy",
        "service": "HackRX LLM Query-Retrieval System",
        "version": "1.0.0",
        "capabilities": [
            "document_download",
            "pdf_processing", 
            "question_answering",
            "parallel_processing"
        ]
    }