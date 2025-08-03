"""
Pydantic models and data structures
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class QueryInput(BaseModel):
    query: str
    doc_name: str

class RegisterInput(BaseModel):
    email: str
    password: str
    name: Optional[str] = ""
    phone: Optional[str] = ""

class LoginInput(BaseModel):
    email: str
    password: Optional[str] = None

class ProfileUpdate(BaseModel):
    user_id: str
    name: str
    email: str
    phone: Optional[str] = ""

class DeleteDocumentRequest(BaseModel):
    user_id: str
    doc_name: str

class DocumentSection(BaseModel):
    section_id: Optional[str] = None
    text: str
    page_number: Optional[int] = None

class DocumentData(BaseModel):
    doc_name: str
    sections: List[Dict[str, Any]]
    file_url: Optional[str] = None
    timestamp: str

class QueryResponse(BaseModel):
    user_id: str
    query: str
    extracted_entities: Dict[str, Any]
    decision: str
    amount: float
    confidence: float
    justifications: List[str]
    clause_references: List[Dict[str, Any]]
    doc_name: str
    processing_summary: Dict[str, Any]

class UserProfile(BaseModel):
    name: str
    email: str
    phone: str

class APIResponse(BaseModel):
    message: str
    user_id: Optional[str] = None
    data: Optional[Dict[str, Any]] = None