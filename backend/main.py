from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
<<<<<<< HEAD
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import auth, storage, credentials, db
=======
from pydantic import BaseModel
import firebase_admin
from firebase_admin import auth, firestore
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
from document_processor import process_document
import os
import shutil
import logging
import re
from datetime import datetime
import spacy
from spacy.matcher import PhraseMatcher
import sys
<<<<<<< HEAD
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
=======

app = FastAPI()
security = HTTPBearer()
db = firestore.client()
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

sys.setrecursionlimit(1000)

<<<<<<< HEAD
# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("spaCy model not found. Please install it with: python -m spacy download en_core_web_sm")
    nlp = None
=======
nlp = spacy.load("en_core_web_sm")
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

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

<<<<<<< HEAD
=======
CUSTOM_ENTITIES = [
    {"label": "AMOUNT", "pattern": [{"LIKE_NUM": True}, {"LOWER": {"IN": ["rs", "inr", "rupees"]}}]},
    {"label": "VEHICLE_TYPE", "pattern": [{"LOWER": {"REGEX": "cc|bike|car|vehicle"}}]},
    {"label": "TIME_PERIOD", "pattern": [{"LOWER": {"IN": ["annual", "monthly", "yearly", "quarterly"]}}]}
]

>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
# Input models
class QueryInput(BaseModel):
    query: str
    doc_name: str

<<<<<<< HEAD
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

=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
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
        
<<<<<<< HEAD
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
=======
        # Store additional user data in Firestore
        user_ref = db.collection("users").document(user.uid)
        user_ref.set({
            "name": input_data.get("name", ""),
            "email": input_data["email"],
            "phone": input_data.get("phone", ""),
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        
        return {
            "uid": user.uid, 
            "email": user.email,
            "name": input_data.get("name", ""),
            "phone": input_data.get("phone", "")
        }
    except Exception as e:
<<<<<<< HEAD
        logger.error(f"Registration error: {str(e)}")
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")

# Login endpoint
@app.post("/login")
<<<<<<< HEAD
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
=======
async def login(input_data: dict):
    try:
        # For Firebase Auth, we need to verify the user exists
        # In a real implementation, you would use Firebase client SDK on frontend
        # and send the ID token to backend for verification
        user = auth.get_user_by_email(input_data["email"])
        
        # Get user data from Firestore
        user_ref = db.collection("users").document(user.uid)
        user_doc = user_ref.get()
        
        if user_doc.exists:
            user_data = user_doc.to_dict()
            return {
                "uid": user.uid,
                "email": user.email,
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
                "name": user_data.get("name", ""),
                "phone": user_data.get("phone", "")
            }
        else:
<<<<<<< HEAD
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
=======
            # If user exists in Auth but not in Firestore, create the document
            user_ref.set({
                "name": user.display_name or "",
                "email": user.email,
                "phone": "",
                "created_at": firestore.SERVER_TIMESTAMP,
                "updated_at": firestore.SERVER_TIMESTAMP
            })
            return {
                "uid": user.uid,
                "email": user.email,
                "name": user.display_name or "",
                "phone": ""
            }
    except auth.UserNotFoundError:
        raise HTTPException(status_code=404, detail="User not found")
    except Exception as e:
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Upload document endpoint 
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
<<<<<<< HEAD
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
=======
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        user_id = decoded_token["uid"]
        logger.info(f"Upload request for user {user_id}, doc_name: {doc_name}")
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        sections = process_document(temp_path, is_pdf=True, user_id=user_id, doc_name=doc_name)
        doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_name)
        doc_ref.set({
            "doc_name": doc_name,
            "sections": sections,
            "timestamp": firestore.SERVER_TIMESTAMP
        })
        os.remove(temp_path)
        return {"user_id": user_id, "doc_name": doc_name, "sections": sections}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")
    
@spacy.Language.component("custom_entity_patterns")
def add_custom_patterns(doc):
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    
    for label, terms in INSURANCE_TERMS.items():
        patterns = []
        for text in terms:
            try:
                pattern = nlp.make_doc(text.lower())
                patterns.append(pattern)
            except Exception as e:
                logger.warning(f"Failed to create pattern for '{text}': {e}")
                continue
        if patterns:
            try:
                matcher.add(label, patterns)
            except Exception as e:
                logger.warning(f"Failed to add patterns for {label}: {e}")

    matches = matcher(doc)
    new_ents = []
    
    for match_id, start, end in matches:
        span = doc[start:end]
        has_overlap = any(
            (span.start <= existing.end and span.end >= existing.start)
            for existing in doc.ents
        )
        if not has_overlap:
            new_ents.append(span)
    
    if new_ents:
        doc.ents = list(doc.ents) + new_ents
    
    return doc

if "custom_entity_patterns" not in nlp.pipe_names:
    nlp.add_pipe("custom_entity_patterns", after="ner")

def safe_process_doc(text):
    """Safely process text with spaCy, handling potential errors."""
    try:
        return nlp(text)
    except Exception as e:
        logger.error(f"Error processing text with spaCy: {e}")
        return nlp("")

# process_query function with enhanced NLP processing
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        user_id = decoded_token["uid"]
        query = input_data.query.strip()
        doc_name = input_data.doc_name.strip()

<<<<<<< HEAD
        # Get document from Realtime Database
        db_ref = get_db_ref()
        if not db_ref:
            raise HTTPException(status_code=500, detail="Database connection error")
            
        doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
        doc_data = doc_ref.get()
        
        if not doc_data:
=======
        query_doc = safe_process_doc(query.lower())
        
        query_analysis = {
            "entities": {},
            "noun_phrases": [],
            "keywords": set()
        }
        
        try:
            query_analysis.update({
                "entities": {ent.text: ent.label_ for ent in query_doc.ents},
                "noun_phrases": [chunk.text for chunk in query_doc.noun_chunks],
                "keywords": {
                    token.lemma_ for token in query_doc 
                    if not token.is_stop and token.pos_ in ['NOUN', 'VERB', 'ADJ', 'PROPN']
                }
            })
        except Exception as e:
            logger.warning(f"Error extracting query features: {e}")

        intent_scores = {
            "coverage_inquiry": len(set(query_doc.text.lower().split()) & 
                                 set(word for words in INSURANCE_TERMS["coverage"] for word in words.split())),
            "claim_process": len(set(query_doc.text.lower().split()) & 
                               set(word for words in sum(CLAIM_PROCESS_KEYWORDS.values(), []) for word in words.split())),
            "premium_inquiry": len(set(query_doc.text.lower().split()) & 
                                 set(INSURANCE_TERMS["premium"]))
        }
        primary_intent = max(intent_scores.items(), key=lambda x: x[1])[0]

        doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_name)
        doc = doc_ref.get()
        
        if not doc.exists:
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
            return {
                "user_id": user_id,
                "query": query,
                "query_intent": [],
                "decision": "unknown",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

<<<<<<< HEAD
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
=======
        sections = doc.to_dict().get("sections", [])
        
        processed_sections = []
        for section in sections:
            if not section.get("text"):
                continue
                
            try:
                section_doc = nlp(section["text"].lower())
                
                relevance = {
                    "text_similarity": float(query_doc.similarity(section_doc)) * 5,
                    "keyword_match": len(query_analysis["keywords"] & 
                                    {token.lemma_ for token in section_doc if not token.is_stop}) * 2,
                    "entity_match": len(set(query_analysis["entities"].keys()) & 
                                    {ent.text for ent in section_doc.ents}) * 3,
                    "intent_match": calculate_intent_match(section_doc, primary_intent) * 4
                }
                
                section_info = {
                    "entities": {ent.text: ent.label_ for ent in section_doc.ents},
                    "amounts": extract_amounts(section_doc),
                    "procedures": extract_procedures(section_doc),
                    "timelines": extract_timelines(section_doc)
                }
                
                total_score = sum(relevance.values())
                if total_score > 0:
                    processed_sections.append({
                        "section": section,
                        "score": total_score,
                        "relevance_factors": relevance,
                        "info": section_info
                    })
            except Exception as e:
                logger.warning(f"Error processing section: {str(e)}")
                continue

        response = generate_enhanced_response(
            user_id, query, query_analysis, primary_intent,
            processed_sections, doc_name
        )

        store_query_response(user_id, input_data.query, doc_name, response)

        return response

>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    except Exception as e:
        logger.error(f"Query error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

<<<<<<< HEAD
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

=======
def calculate_intent_match(doc, intent):
    """Calculate how well a section matches the query intent."""
    intent_keywords = {
        "coverage_inquiry": INSURANCE_TERMS["coverage"],
        "claim_process": sum(CLAIM_PROCESS_KEYWORDS.values(), []),
        "premium_inquiry": INSURANCE_TERMS["premium"]
    }
    
    keywords = set(word.lower() for word in intent_keywords.get(intent, []))
    
    doc_words = set(token.lemma_.lower() for token in doc if not token.is_stop)
    match_count = len(keywords & doc_words)
    
    if intent == "claim_process":
        has_steps = any(token.text in ["step", "procedure", "process"] for token in doc)
        has_timeline = any(ent.label_ in ["DATE", "TIME"] for ent in doc.ents)
        return match_count + (2 if has_steps else 0) + (1 if has_timeline else 0)
    
    return match_count

def extract_amounts(doc):
    """Extract monetary amounts and percentages from text."""
    amounts = []
    
    currency_pattern = r'(?:rs\.?|inr)?\s*(\d+(?:,\d+)*(?:\.\d{2})?)'
    matches = re.finditer(currency_pattern, doc.text.lower())
    for match in matches:
        amount = float(match.group(1).replace(',', ''))
        amounts.append({
            "value": amount,
            "type": "currency",
            "text": match.group(0)
        })
    
    for ent in doc.ents:
        if ent.label_ == "PERCENT":
            try:
                value = float(re.search(r'\d+', ent.text).group())
                amounts.append({
                    "value": value,
                    "type": "percentage",
                    "text": ent.text
                })
            except (AttributeError, ValueError):
                continue
    
    return amounts

def extract_procedures(doc):
    """Extract procedural steps and requirements from text."""
    procedures = []
    
    sentences = list(doc.sents)  
    
    procedure_blocks = []
    current_block = []
    
    for sent in sentences:
        sent_text = sent.text.strip()
        
        if any(kw in sent_text.lower() for kw in ["procedure", "process", "steps", "how to"]):
            if current_block:
                procedure_blocks.append(current_block)
            current_block = [sent_text]
        elif current_block:
            
            if (re.match(r'^[0-9ivx]+[\.\)]\s|^\-\s|^\•\s', sent_text) or
                any(token.pos_ == "VERB" for token in sent[:1])):
                current_block.append(sent_text)
    
    if current_block:
        procedure_blocks.append(current_block)
    
    for block in procedure_blocks:
        if len(block) > 1: 
            procedures.append({
                "name": block[0],
                "steps": block[1:]
            })
    
    return procedures

def extract_timelines(doc):
    """Extract time-related information and deadlines."""
    timelines = []
    
    for ent in doc.ents:
        if ent.label_ in ["TIME", "DATE"]:
            sent = next(sent for sent in doc.sents if ent.start >= sent.start and ent.end <= sent.end)
            
            is_deadline = any(word in sent.text.lower() for word in ["within", "before", "by", "deadline"])
            
            timelines.append({
                "type": "deadline" if is_deadline else "duration",
                "value": ent.text,
                "context": sent.text
            })
    
    return timelines

def generate_enhanced_response(user_id, query, analysis, intent, sections, doc_name):
    """Generate a context-aware response based on query analysis and matching sections."""
    if not sections:
        return create_empty_response(user_id, query, analysis)
    
    sections.sort(key=lambda x: x["score"], reverse=True)
    top_section = sections[0]
    
    decision = "information"
    justifications = []
    relevant_amounts = []
    
    if intent == "claim_process":
        decision, justifications, relevant_amounts = process_claim_query(sections)
    elif intent == "coverage_inquiry":
        decision, justifications, relevant_amounts = process_coverage_query(sections)
    elif intent == "premium_inquiry":
        decision, justifications, relevant_amounts = process_premium_query(sections)
    else:
        decision, justifications, relevant_amounts = process_general_query(sections)

    return {
        "user_id": user_id,
        "query": query,
        "query_intent": list(analysis["keywords"]),
        "extracted_entities": analysis["entities"],
        "noun_phrases": analysis["noun_phrases"],
        "decision": decision,
        "amount": relevant_amounts[0] if relevant_amounts else 0,
        "justifications": justifications,
        "references": generate_references(sections[:2])
    }

def process_claim_query(sections):
    """Process claim-related queries."""
    procedures = []
    timelines = []
    justifications = []
    amounts = []
    
    for section in sections[:2]:
        section_text = section["section"]["text"].lower()
        
        if "process" in section_text or "procedure" in section_text:
            steps = extract_steps_from_text(section_text)
            if steps:
                justifications.extend(steps)
        
        for timeline in section["info"]["timelines"]:
            if any(word in timeline["context"].lower() for word in ["claim", "submit", "contact", "report"]):
                justifications.append(f"Timeline: {timeline['value']}")
    
    return "information", justifications, amounts

def process_coverage_query(sections):
    """Process coverage-related queries."""
    is_covered = False
    justifications = []
    amounts = []
    
    for section in sections[:2]:
        text = section["section"]["text"].lower()
        if "not covered" in text or "excluded" in text:
            is_covered = False
            justifications.append(f"❌ {section['section']['text']}")
        elif "covered" in text or "includes" in text:
            is_covered = True
            justifications.append(f"✓ {section['section']['text']}")
            
        for amount in section["info"]["amounts"]:
            if "limit" in text or "coverage" in text:
                amounts.append(amount["value"])
    
    return "rejected" if not is_covered else "approved", justifications, amounts

def process_premium_query(sections):
    """Process premium-related queries."""
    justifications = []
    amounts = []
    
    for section in sections[:2]:
        text = section["section"]["text"].lower()
        if "premium" in text:
            for amount in section["info"]["amounts"]:
                if "inr" in amount["text"].lower() or "rs" in amount["text"].lower():
                    amounts.append(amount["value"])
                    justifications.append(f"Premium amount: INR {amount['value']:,.2f}")
    
    return "information", justifications, amounts

def process_general_query(sections):
    """Process general information queries."""
    justifications = []
    amounts = []
    
    for section in sections[:2]:
        if section["score"] > 10: 
            justifications.append(section["section"]["text"])
    
    return "information", justifications, amounts

def extract_steps_from_text(text):
    """Extract procedural steps from text."""
    steps = []
    for line in text.split('\n'):
        line = line.strip()
        if re.match(r'^(\d+\.|\*|\-|\•)\s+', line) or any(word in line.lower() for word in ["first", "then", "next", "finally"]):
            steps.append(line)
    return steps

def generate_references(sections):
    """Generate clean references without irrelevant information."""
    return [{
        "section_id": section["section"]["section_id"],
        "text": section["section"]["text"],
        "relevance": section["score"],
        "entities": {
            k: v for k, v in section["info"]["entities"].items()
            if not k.isdigit() and not any(c.isdigit() for c in k)  
        },
        "amounts": [
            amount for amount in section["info"]["amounts"]
            if amount["type"] == "currency" and  
            any(kw in amount["text"].lower() for kw in ["rs", "inr", "rupees"])  
        ]
    } for section in sections]

def store_query_response(user_id, query, doc_name, response):
    """Store the query and response in Firestore."""
    batch = db.batch()
    query_ref = db.collection("users").document(user_id).collection("queries").document()
    batch.set(query_ref, {
        "query": query,
        "doc_name": doc_name,
        "response": response,
        "timestamp": firestore.SERVER_TIMESTAMP
    })
    batch.commit()
    
def create_empty_response(user_id, query, analysis):
    """Create a response when no relevant sections are found."""
    return {
        "user_id": user_id,
        "query": query,
        "query_intent": list(analysis["keywords"]) if analysis["keywords"] else [],
        "extracted_entities": analysis["entities"],
        "noun_phrases": analysis["noun_phrases"],
        "decision": "unknown",
        "amount": 0,
        "justifications": ["No relevant information found in the policy"],
        "references": []
    }
    
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
# Delete document endpoint
@app.delete("/delete_document")
async def delete_document(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
<<<<<<< HEAD
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
=======
        decoded_token = auth.verify_id_token(credentials.credentials)
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        user_id = request_data.get("user_id")
        doc_name = request_data.get("doc_name")
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        if not doc_name:
            raise HTTPException(status_code=400, detail="Document name is required")
        
        logger.info(f"Delete document request for user {user_id}, doc_name: {doc_name}")
        
<<<<<<< HEAD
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
=======
        # Delete document from Firestore
        doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_name)
        doc = doc_ref.get()
        
        if not doc.exists:
            raise HTTPException(status_code=404, detail="Document not found")
        
        doc_ref.delete()
        
        # Also delete related queries for this document
        queries_ref = db.collection("users").document(user_id).collection("queries")
        queries = queries_ref.where("doc_name", "==", doc_name).get()
        
        batch = db.batch()
        for query in queries:
            batch.delete(query.reference)
        batch.commit()
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        
        return {"message": f"Document '{doc_name}' deleted successfully", "user_id": user_id}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Delete document error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

<<<<<<< HEAD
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

=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
# Get profile endpoint
@app.get("/profile")
async def get_profile(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
<<<<<<< HEAD
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
=======
        decoded_token = auth.verify_id_token(credentials.credentials)
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"Get profile request for user {user_id}")
        
<<<<<<< HEAD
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
=======
        # Get user profile from Firestore
        user_ref = db.collection("users").document(user_id)
        user_doc = user_ref.get()
        
        if user_doc.exists:
            user_data = user_doc.to_dict()
            return {
                "user_id": user_id,
                "profile": {
                    "name": user_data.get("name", ""),
                    "email": user_data.get("email", ""),
                    "phone": user_data.get("phone", "")
                }
            }
        else:
            # Return default profile if user doesn't exist
            return {
                "user_id": user_id,
                "profile": {
                    "name": "",
                    "email": "",
                    "phone": ""
                }
            }
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Get profile error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching profile: {str(e)}")

# Update profile endpoint
@app.put("/update_profile")
async def update_profile(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
<<<<<<< HEAD
        decoded_token = auth.verify_id_token(credentials.credentials, check_revoked=False, clock_skew_seconds=10)
=======
        decoded_token = auth.verify_id_token(credentials.credentials)
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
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
        
<<<<<<< HEAD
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
=======
        # Update user profile in Firestore
        user_ref = db.collection("users").document(user_id)
        user_doc = user_ref.get()
        
        if user_doc.exists:
            # Update existing profile
            user_ref.update({
                "name": name,
                "email": email,
                "phone": phone or "",
                "updated_at": firestore.SERVER_TIMESTAMP
            })
        else:
            # Create new profile
            user_ref.set({
                "name": name,
                "email": email,
                "phone": phone or "",
                "created_at": firestore.SERVER_TIMESTAMP,
                "updated_at": firestore.SERVER_TIMESTAMP
            })
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        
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

<<<<<<< HEAD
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
=======
# Documents endpoint
@app.get("/documents")
async def get_documents(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"Documents request for user {user_id}")
        docs_ref = db.collection("users").document(user_id).collection("documents")
        docs = docs_ref.order_by("timestamp", direction=firestore.Query.DESCENDING).get()
        
        documents = []
        for doc in docs:
            doc_data = doc.to_dict()
            documents.append({
                "doc_name": doc_data.get("doc_name", ""),
                "sections": doc_data.get("sections", []),
                "timestamp": doc_data.get("timestamp")
            })
        
        return {"user_id": user_id, "documents": documents}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Documents error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving documents: {str(e)}")

# Query history endpoint 
@app.get("/history")
async def get_history(user_id: str, doc_name: str = None, start_date: str = None, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        logger.info(f"History request for user {user_id}")
        queries_ref = db.collection("users").document(user_id).collection("queries")
        query = queries_ref.order_by("timestamp", direction=firestore.Query.DESCENDING)

        if doc_name:
            query = query.where("doc_name", "==", doc_name)
        if start_date:
            start_timestamp = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.where("timestamp", ">=", start_timestamp)

        snapshots = query.get()
        history = [doc.to_dict() for doc in snapshots]
        return {"user_id": user_id, "history": history}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06


