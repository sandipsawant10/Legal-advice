from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import auth, storage, credentials, db
from document_processor import process_document
import os
import shutil
import logging
import re
from datetime import datetime
import spacy
from spacy.matcher import PhraseMatcher
import sys
import json
import uuid

# Initialize Firebase Admin SDK with environment variables or default config
try:
    # Try to initialize with service account file if it exists
    if os.path.exists("firebase_credentials.json"):
        cred = credentials.Certificate("firebase_credentials.json")
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
            'storageBucket': 'hostelease-bb467.firebasestorage.app'
        })
        print("Firebase initialized with firebase_credentials.json")
    elif os.path.exists("firebase-service-account.json"):
        cred = credentials.Certificate("firebase-service-account.json")
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
            'storageBucket': 'hostelease-bb467.firebasestorage.app'
        })
        print("Firebase initialized with service account file")
    elif os.path.exists("firebase-config.json"):
        cred = credentials.Certificate("firebase-config.json")
        firebase_admin.initialize_app(cred, {
            'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
            'storageBucket': 'hostelease-bb467.firebasestorage.app'
        })
        print("Firebase initialized with config file")
    else:
        # Initialize with default credentials (for development)
        # This will work if you have Firebase emulator running
        firebase_admin.initialize_app(options={
            'databaseURL': 'https://hostelease-bb467-default-rtdb.firebaseio.com/',
            'storageBucket': 'hostelease-bb467.firebasestorage.app'
        })
        print("Firebase initialized with default settings")
except Exception as e:
    print(f"Firebase initialization warning: {e}")
    print("Some Firebase features may not work without proper configuration")
    # Initialize a minimal app for development
    try:
        firebase_admin.initialize_app()
        print("Firebase initialized with minimal configuration")
    except:
        print("Could not initialize Firebase - running in offline mode")

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

sys.setrecursionlimit(1000)

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("spaCy model not found. Please install it with: python -m spacy download en_core_web_sm")
    nlp = None

INSURANCE_TERMS = {
    "coverage": ["cover", "coverage", "covered", "insure", "insurance", "protect", "protection"],
    "claims": ["claim", "process", "procedure", "file", "submit", "reimburse", "reimbursement"],
    "benefits": ["benefit", "payout", "compensation", "amount", "sum"],
    "exclusions": ["exclude", "exclusion", "not covered", "exception", "exempt"],
    "medical": ["hospital", "treatment", "medical", "surgery", "doctor", "emergency"],
    "accident": ["accident", "injury", "damage", "crash", "collision"],
    "premium": ["premium", "payment", "cost", "price", "fee", "charge"],
    "vehicle": ["vehicle", "car", "bike", "automobile", "two-wheeler", "four-wheeler"]
}

CLAIM_PROCESS_KEYWORDS = {
    "cashless": ["cashless", "network hospital", "pre-authorization", "pre-auth", "direct billing"],
    "reimbursement": ["reimbursement", "reimburse", "pay and claim", "submit claim"],
    "documentation": ["documents", "bills", "receipts", "forms", "papers"],
    "timeline": ["deadline", "within", "hours", "days", "time limit"]
}

# Input models
class QueryInput(BaseModel):
    query: str
    doc_name: str

# Helper function to get database reference
def get_db_ref():
    try:
        return db.reference()
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return None

# Helper function to get storage bucket
def get_storage_bucket():
    try:
        return storage.bucket()
    except Exception as e:
        logger.error(f"Storage connection error: {e}")
        return None

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Backend is running"}

# Register endpoint
@app.post("/register")
async def register(input_data: dict):
    try:
        # Create user in Firebase Auth
        user = auth.create_user(
            email=input_data["email"], 
            password=input_data["password"],
            display_name=input_data.get("name", "")
        )
        
        # Store additional user data in Realtime Database
        db_ref = get_db_ref()
        if db_ref:
            user_ref = db_ref.child("users").child(user.uid)
            user_ref.set({
                "name": input_data.get("name", ""),
                "email": input_data["email"],
                "phone": input_data.get("phone", ""),
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            })
        
        return {
            "uid": user.uid, 
            "email": user.email,
            "name": input_data.get("name", ""),
            "phone": input_data.get("phone", "")
        }
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")

# Login endpoint
@app.post("/login")
async def login(input_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        logger.info(f"Login attempt for email: {input_data.get('email', 'unknown')}")
        logger.info(f"Token length: {len(credentials.credentials) if credentials.credentials else 0}")
        
        # Verify Firebase ID token from Authorization header with clock skew tolerance
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        user_id = decoded_token["uid"]
        email = decoded_token["email"]
        
        logger.info(f"Token verified successfully for user: {user_id}")
        
        # Get user data from Realtime Database
        db_ref = get_db_ref()
        user_data = {}
        if db_ref:
            user_ref = db_ref.child("users").child(user_id)
            user_data = user_ref.get() or {}
            logger.info(f"User data retrieved: {bool(user_data)}")
        
        if user_data:
            return {
                "uid": user_id,
                "email": email,
                "name": user_data.get("name", ""),
                "phone": user_data.get("phone", "")
            }
        else:
            # If user exists in Auth but not in Database, create the record
            if db_ref:
                user_ref = db_ref.child("users").child(user_id)
                user_ref.set({
                    "name": decoded_token.get("name", ""),
                    "email": email,
                    "phone": "",
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                })
                logger.info(f"New user record created for: {user_id}")
            return {
                "uid": user_id,
                "email": email,
                "name": decoded_token.get("name", ""),
                "phone": ""
            }
    except auth.InvalidIdTokenError as e:
        logger.error(f"Invalid token error: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Upload document endpoint 
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    temp_path = None
    try:
        print(f"=== UPLOAD REQUEST RECEIVED ===")
        print(f"File: {file.filename}")
        print(f"Doc name: {doc_name}")
        print(f"File size: {file.size if hasattr(file, 'size') else 'unknown'}")
        
        # Verify token with clock skew tolerance
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        user_id = decoded_token["uid"]
        logger.info(f"Upload request for user {user_id}, doc_name: {doc_name}")
        print(f"User ID: {user_id}")
        
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # Save file temporarily
        temp_path = f"temp_{file.filename}"
        print(f"Saving file temporarily to: {temp_path}")
        
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        file_size = os.path.getsize(temp_path)
        print(f"File saved successfully, size: {file_size} bytes")

        # Process document
        print("Processing document...")
        sections = process_document(temp_path, is_pdf=True, user_id=user_id, doc_name=doc_name)
        print(f"Document processed, found {len(sections)} sections")
        
        # Upload file to Firebase Storage
        print("Uploading to Firebase Storage...")
        bucket = get_storage_bucket()
        file_url = None
        
        if bucket:
            try:
                blob_name = f"documents/{user_id}/{doc_name}.pdf"
                print(f"Storage blob name: {blob_name}")
                blob = bucket.blob(blob_name)
                blob.upload_from_filename(temp_path)
                
                # Make the blob publicly readable
                blob.make_public()
                file_url = blob.public_url
                print(f"File uploaded successfully to: {file_url}")
            except Exception as storage_error:
                print(f"Storage upload error: {storage_error}")
                logger.error(f"Storage upload error: {storage_error}")
                # Continue without file URL - document processing can still work
        else:
            print("Warning: Storage bucket not available")
            logger.warning("Storage bucket not available")
        
        # Store document data in Realtime Database
        print("Storing document data in database...")
        db_ref = get_db_ref()
        if db_ref:
            doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
            doc_data = {
                "doc_name": doc_name,
                "sections": sections,
                "file_url": file_url,
                "timestamp": datetime.now().isoformat()
            }
            doc_ref.set(doc_data)
            print("Document data stored successfully")
        else:
            print("Warning: Database not available")
            logger.warning("Database not available")
        
        # Clean up temp file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
            print("Temporary file cleaned up")
        
        print("=== UPLOAD COMPLETED SUCCESSFULLY ===")
        return {
            "user_id": user_id, 
            "doc_name": doc_name, 
            "sections": sections,
            "file_url": file_url,
            "message": "Document uploaded and processed successfully"
        }
        
    except auth.InvalidIdTokenError as e:
        print(f"Authentication error: {e}")
        logger.error(f"Authentication error: {e}")
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        print(f"Upload error: {str(e)}")
        logger.error(f"Upload error: {str(e)}", exc_info=True)
        
        # Clean up temp file on error
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                print("Temporary file cleaned up after error")
            except:
                pass
                
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

# Process query endpoint
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        user_id = decoded_token["uid"]
        query = input_data.query.strip()
        doc_name = input_data.doc_name.strip()

        # Get document from Realtime Database
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
            
        doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
        doc_data = doc_ref.get()
        
        if not doc_data:
            return {
                "user_id": user_id,
                "query": query,
                "query_intent": [],
                "decision": "unknown",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

        sections = doc_data.get("sections", [])
        
        # Simple query processing (without spaCy if not available)
        if nlp:
            response = process_query_with_nlp(user_id, query, sections, doc_name)
        else:
            response = process_query_simple(user_id, query, sections, doc_name)

        # Store query response in Realtime Database
        query_id = str(uuid.uuid4())
        query_ref = db_ref.child("users").child(user_id).child("queries").child(query_id)
        query_ref.set({
            "query": query,
            "doc_name": doc_name,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })

        return response

    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Query error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

def extract_entities_from_query(query):
    """Extract key entities from the query using pattern matching"""
    import re
    
    entities = {}
    query_lower = query.lower()
    
    # Extract age
    age_patterns = [
        r'(\d+)[-\s]*(?:year|yr|y)[-\s]*old',
        r'(\d+)[-\s]*(?:years|yrs)',
        r'age\s*(\d+)',
        r'(\d+)m\b',  # 46M format
        r'(\d+)f\b'   # 46F format
    ]
    for pattern in age_patterns:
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
    medical_terms = [
        'surgery', 'operation', 'procedure', 'treatment', 'therapy',
        'knee', 'hip', 'heart', 'brain', 'spine', 'shoulder', 'ankle',
        'cancer', 'diabetes', 'hypertension', 'accident', 'injury'
    ]
    procedures = []
    for term in medical_terms:
        if term in query_lower:
            procedures.append(term)
    if procedures:
        entities['procedures'] = procedures
    
    # Extract locations (Indian cities)
    indian_cities = [
        'mumbai', 'delhi', 'bangalore', 'hyderabad', 'chennai', 'kolkata',
        'pune', 'ahmedabad', 'jaipur', 'lucknow', 'kanpur', 'nagpur',
        'indore', 'thane', 'bhopal', 'visakhapatnam', 'pimpri', 'patna'
    ]
    for city in indian_cities:
        if city in query_lower:
            entities['location'] = city.title()
            break
    
    # Extract policy duration
    duration_patterns = [
        r'(\d+)[-\s]*(?:month|months|mon)[-\s]*(?:old|policy)',
        r'(\d+)[-\s]*(?:year|years|yr)[-\s]*(?:old|policy)',
        r'policy.*?(\d+)[-\s]*(?:month|months)',
        r'(\d+)[-\s]*month.*?policy'
    ]
    for pattern in duration_patterns:
        match = re.search(pattern, query_lower)
        if match:
            entities['policy_duration_months'] = int(match.group(1))
            if 'year' in pattern:
                entities['policy_duration_months'] *= 12
            break
    
    return entities

def analyze_coverage_decision(query, entities, relevant_sections):
    """Analyze coverage decision based on extracted entities and relevant sections"""
    
    # Default response structure
    decision_data = {
        "decision": "rejected",
        "amount": 0,
        "confidence": 0.0,
        "justifications": [],
        "clause_references": []
    }
    
    if not relevant_sections:
        decision_data["justifications"] = ["No relevant policy clauses found for this query"]
        return decision_data
    
    # Analyze each relevant section
    coverage_indicators = []
    exclusion_indicators = []
    amount_indicators = []
    
    for section in relevant_sections[:3]:  # Analyze top 3 sections
        section_text = section["section"]["text"].lower()
        
        # Check for coverage indicators
        coverage_keywords = [
            'covered', 'eligible', 'included', 'payable', 'reimbursable',
            'benefit', 'compensation', 'allowable', 'approved'
        ]
        
        exclusion_keywords = [
            'excluded', 'not covered', 'not eligible', 'not payable',
            'excluded from', 'limitation', 'restriction', 'waiting period'
        ]
        
        # Count coverage vs exclusion indicators
        coverage_score = sum(1 for keyword in coverage_keywords if keyword in section_text)
        exclusion_score = sum(1 for keyword in exclusion_keywords if keyword in section_text)
        
        if coverage_score > exclusion_score:
            coverage_indicators.append({
                "section": section["section"],
                "score": coverage_score,
                "type": "coverage"
            })
        elif exclusion_score > 0:
            exclusion_indicators.append({
                "section": section["section"],
                "score": exclusion_score,
                "type": "exclusion"
            })
        
        # Look for amount/sum insured information
        import re
        amount_patterns = [
            r'(?:rs\.?|rupees?|inr)\s*(\d+(?:,\d+)*(?:\.\d+)?)',
            r'(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:rs\.?|rupees?|inr)',
            r'sum\s+insured.*?(\d+(?:,\d+)*)',
            r'coverage.*?(\d+(?:,\d+)*)',
            r'limit.*?(\d+(?:,\d+)*)'
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, section_text)
            for match in matches:
                try:
                    amount = float(match.replace(',', ''))
                    amount_indicators.append(amount)
                except:
                    continue
    
    # Make decision based on analysis
    if coverage_indicators and len(coverage_indicators) >= len(exclusion_indicators):
        decision_data["decision"] = "approved"
        decision_data["confidence"] = min(0.9, 0.6 + (len(coverage_indicators) * 0.1))
        
        # Set amount if found
        if amount_indicators:
            decision_data["amount"] = max(amount_indicators)  # Take highest amount found
        
        # Build justifications
        justifications = []
        clause_refs = []
        
        for indicator in coverage_indicators[:2]:
            section_text = indicator["section"]["text"]
            justifications.append(f"Coverage confirmed: {section_text[:200]}...")
            clause_refs.append({
                "clause_id": indicator["section"].get("section_id", "unknown"),
                "text": section_text,
                "relevance": "coverage_confirmation"
            })
        
        decision_data["justifications"] = justifications
        decision_data["clause_references"] = clause_refs
        
    elif exclusion_indicators:
        decision_data["decision"] = "rejected"
        decision_data["confidence"] = min(0.9, 0.6 + (len(exclusion_indicators) * 0.1))
        
        justifications = []
        clause_refs = []
        
        for indicator in exclusion_indicators[:2]:
            section_text = indicator["section"]["text"]
            justifications.append(f"Exclusion found: {section_text[:200]}...")
            clause_refs.append({
                "clause_id": indicator["section"].get("section_id", "unknown"),
                "text": section_text,
                "relevance": "exclusion_clause"
            })
        
        decision_data["justifications"] = justifications
        decision_data["clause_references"] = clause_refs
        
    else:
        decision_data["decision"] = "requires_review"
        decision_data["confidence"] = 0.3
        decision_data["justifications"] = [
            "Policy clauses found but decision requires manual review",
            f"Found {len(relevant_sections)} relevant sections but no clear coverage/exclusion indicators"
        ]
        decision_data["clause_references"] = [{
            "clause_id": section["section"].get("section_id", f"section_{i}"),
            "text": section["section"]["text"][:200] + "...",
            "relevance": "requires_review"
        } for i, section in enumerate(relevant_sections[:2])]
    
    return decision_data

def process_query_simple(user_id, query, sections, doc_name):
    """Enhanced query processing for hackathon requirements"""
    
    # Step 1: Extract entities from query
    extracted_entities = extract_entities_from_query(query)
    
    # Step 2: Enhanced semantic search
    query_lower = query.lower()
    relevant_sections = []
    
    # Create expanded search terms based on extracted entities
    search_terms = query_lower.split()
    
    # Add related terms based on entities
    if 'procedures' in extracted_entities:
        for procedure in extracted_entities['procedures']:
            if procedure == 'knee':
                search_terms.extend(['orthopedic', 'joint', 'ligament', 'meniscus'])
            elif procedure == 'surgery':
                search_terms.extend(['operation', 'surgical', 'procedure'])
    
    # Enhanced scoring with semantic understanding
    for i, section in enumerate(sections):
        section_text = section.get("text", "").lower()
        score = 0
        
        # Keyword matching with weights
        for term in search_terms:
            if term in section_text:
                # Higher weight for exact matches
                score += 2
                # Bonus for medical terms
                if term in ['surgery', 'treatment', 'procedure', 'coverage', 'benefit']:
                    score += 1
        
        # Bonus for sections containing policy-relevant terms
        policy_terms = ['covered', 'excluded', 'eligible', 'benefit', 'claim', 'reimbursement']
        for term in policy_terms:
            if term in section_text:
                score += 1
        
        if score > 0:
            relevant_sections.append({
                "section": section,
                "score": score
            })
    
    # Sort by relevance score
    relevant_sections.sort(key=lambda x: x["score"], reverse=True)
    
    # Step 3: Analyze coverage decision
    decision_analysis = analyze_coverage_decision(query, extracted_entities, relevant_sections)
    
    # Step 4: Build structured response
    response = {
        "user_id": user_id,
        "query": query,
        "extracted_entities": extracted_entities,
        "decision": decision_analysis["decision"],
        "amount": decision_analysis["amount"],
        "confidence": decision_analysis["confidence"],
        "justifications": decision_analysis["justifications"],
        "clause_references": decision_analysis["clause_references"],
        "doc_name": doc_name,
        "processing_summary": {
            "entities_found": len(extracted_entities),
            "relevant_sections": len(relevant_sections),
            "decision_confidence": decision_analysis["confidence"]
        }
    }
    
    # Fallback if no relevant sections found
    if not relevant_sections:
        response.update({
            "decision": "insufficient_information",
            "justifications": [
                "No relevant policy clauses found for this specific query",
                "Please provide more specific details or check if the document contains relevant coverage information"
            ],
            "clause_references": []
        })
    
    return response

def process_query_with_nlp(user_id, query, sections, doc_name):
    """Enhanced query processing with spaCy"""
    # This would contain the original NLP processing logic
    # For now, fall back to simple processing
    return process_query_simple(user_id, query, sections, doc_name)

# Delete document endpoint
@app.delete("/delete_document")
async def delete_document(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        user_id = request_data.get("user_id")
        doc_name = request_data.get("doc_name")
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        if not doc_name:
            raise HTTPException(status_code=400, detail="Document name is required")
        
        logger.info(f"Delete document request for user {user_id}, doc_name: {doc_name}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        # Delete document from Realtime Database
        doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
        doc_data = doc_ref.get()
        
        if not doc_data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from Firebase Storage
        bucket = get_storage_bucket()
        if bucket and doc_data.get("file_url"):
            try:
                blob_name = f"documents/{user_id}/{doc_name}.pdf"
                blob = bucket.blob(blob_name)
                blob.delete()
            except Exception as e:
                logger.warning(f"Could not delete file from storage: {e}")
        
        # Delete document data
        doc_ref.delete()
        
        # Delete related queries
        queries_ref = db_ref.child("users").child(user_id).child("queries")
        queries = queries_ref.get() or {}
        for query_id, query_data in queries.items():
            if query_data.get("doc_name") == doc_name:
                queries_ref.child(query_id).delete()
        
        return {"message": f"Document '{doc_name}' deleted successfully", "user_id": user_id}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Delete document error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

# Get documents endpoint
@app.get("/documents")
async def get_documents(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"Documents request for user {user_id}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        docs_ref = db_ref.child("users").child(user_id).child("documents")
        docs_data = docs_ref.get() or {}
        
        documents = []
        for doc_name, doc_data in docs_data.items():
            documents.append({
                "doc_name": doc_data.get("doc_name", doc_name),
                "sections": doc_data.get("sections", []),
                "timestamp": doc_data.get("timestamp"),
                "file_url": doc_data.get("file_url")
            })
        
        # Sort by timestamp (newest first)
        documents.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        return {"user_id": user_id, "documents": documents}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Documents error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving documents: {str(e)}")

# Query history endpoint 
@app.get("/history")
async def get_history(user_id: str, doc_name: str = None, start_date: str = None, limit: int = 50, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        print(f"=== HISTORY REQUEST RECEIVED ===")
        print(f"User ID: {user_id}")
        print(f"Token (first 50 chars): {credentials.credentials[:50]}...")
        logger.info(f"History request received for user {user_id}")
        
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        print(f"Token decoded successfully. Token UID: {decoded_token['uid']}")
        logger.info(f"Token decoded successfully. Token UID: {decoded_token['uid']}")
        
        if decoded_token["uid"] != user_id:
            print(f"UID MISMATCH: token UID {decoded_token['uid']} != requested user_id {user_id}")
            logger.error(f"UID mismatch: token UID {decoded_token['uid']} != requested user_id {user_id}")
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        print(f"Authentication successful for user {user_id}")
        logger.info(f"Authentication successful for user {user_id}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        queries_ref = db_ref.child("users").child(user_id).child("queries")
        queries_data = queries_ref.get() or {}
        
        history = []
        for query_id, query_data in queries_data.items():
            # Filter by doc_name if provided
            if doc_name and query_data.get("doc_name") != doc_name:
                continue
            
            # Filter by start_date if provided
            if start_date:
                try:
                    query_timestamp = datetime.fromisoformat(query_data.get("timestamp", ""))
                    start_timestamp = datetime.strptime(start_date, "%Y-%m-%d")
                    if query_timestamp < start_timestamp:
                        continue
                except:
                    continue
            
            history.append(query_data)
        
        # Sort by timestamp (newest first) and apply limit
        history.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Apply limit to reduce data transfer
        if limit and limit > 0:
            history = history[:limit]
        
        logger.info(f"Retrieved {len(history)} history items for user {user_id} (limit: {limit})")
        return {"user_id": user_id, "history": history}
    except auth.InvalidIdTokenError as e:
        logger.error(f"Invalid ID token error: {str(e)}")
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

# Get profile endpoint
@app.get("/profile")
async def get_profile(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"Get profile request for user {user_id}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        user_ref = db_ref.child("users").child(user_id)
        user_data = user_ref.get() or {}
        
        return {
            "user_id": user_id,
            "profile": {
                "name": user_data.get("name", ""),
                "email": user_data.get("email", ""),
                "phone": user_data.get("phone", "")
            }
        }
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Get profile error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching profile: {str(e)}")

# Update profile endpoint
@app.put("/update_profile")
async def update_profile(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        user_id = request_data.get("user_id")
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        # Extract profile data
        name = request_data.get("name")
        email = request_data.get("email")
        phone = request_data.get("phone")
        
        if not name or not email:
            raise HTTPException(status_code=400, detail="Name and email are required")
        
        logger.info(f"Update profile request for user {user_id}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        user_ref = db_ref.child("users").child(user_id)
        user_data = user_ref.get() or {}
        
        # Update profile
        user_ref.update({
            "name": name,
            "email": email,
            "phone": phone or "",
            "updated_at": datetime.now().isoformat()
        })
        
        return {
            "message": "Profile updated successfully",
            "user_id": user_id,
            "profile": {
                "name": name,
                "email": email,
                "phone": phone
            }
        }
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Update profile error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error updating profile: {str(e)}")

# View document endpoint
@app.get("/view_document")
async def view_document(user_id: str, doc_name: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"View document request for user {user_id}, document {doc_name}")
        
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
        
        # Get document data from database
        doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
        doc_data = doc_ref.get()
        
        if not doc_data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        file_url = doc_data.get("file_url")
        if not file_url:
            raise HTTPException(status_code=404, detail="Document file URL not found")
        
        # Return document metadata and file URL for frontend to handle
        return {
            "user_id": user_id,
            "doc_name": doc_name,
            "file_url": file_url,
            "sections": doc_data.get("sections", []),
            "timestamp": doc_data.get("timestamp"),
            "message": "Document retrieved successfully"
        }
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"View document error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error viewing document: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)


