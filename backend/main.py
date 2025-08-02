from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import firebase_admin
from firebase_admin import auth, firestore
from document_processor import process_document
import os
import shutil
import logging
import re
from datetime import datetime
import spacy
from spacy.matcher import PhraseMatcher
import sys

app = FastAPI()
security = HTTPBearer()
db = firestore.client()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

sys.setrecursionlimit(1000)

nlp = spacy.load("en_core_web_sm")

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

CUSTOM_ENTITIES = [
    {"label": "AMOUNT", "pattern": [{"LIKE_NUM": True}, {"LOWER": {"IN": ["rs", "inr", "rupees"]}}]},
    {"label": "VEHICLE_TYPE", "pattern": [{"LOWER": {"REGEX": "cc|bike|car|vehicle"}}]},
    {"label": "TIME_PERIOD", "pattern": [{"LOWER": {"IN": ["annual", "monthly", "yearly", "quarterly"]}}]}
]

# Input models
class QueryInput(BaseModel):
    query: str
    doc_name: str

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
        
        # Store additional user data in Firestore
        user_ref = db.collection("users").document(user.uid)
        user_ref.set({
            "name": input_data.get("name", ""),
            "email": input_data["email"],
            "phone": input_data.get("phone", ""),
            "created_at": firestore.SERVER_TIMESTAMP,
            "updated_at": firestore.SERVER_TIMESTAMP
        })
        
        return {
            "uid": user.uid, 
            "email": user.email,
            "name": input_data.get("name", ""),
            "phone": input_data.get("phone", "")
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")

# Login endpoint
@app.post("/login")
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
                "name": user_data.get("name", ""),
                "phone": user_data.get("phone", "")
            }
        else:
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
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Upload document endpoint 
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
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
        user_id = decoded_token["uid"]
        query = input_data.query.strip()
        doc_name = input_data.doc_name.strip()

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
            return {
                "user_id": user_id,
                "query": query,
                "query_intent": [],
                "decision": "unknown",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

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

    except Exception as e:
        logger.error(f"Query error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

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
    
# Delete document endpoint
@app.delete("/delete_document")
async def delete_document(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        user_id = request_data.get("user_id")
        doc_name = request_data.get("doc_name")
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        if not doc_name:
            raise HTTPException(status_code=400, detail="Document name is required")
        
        logger.info(f"Delete document request for user {user_id}, doc_name: {doc_name}")
        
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
        
        return {"message": f"Document '{doc_name}' deleted successfully", "user_id": user_id}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Delete document error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

# Get profile endpoint
@app.get("/profile")
async def get_profile(user_id: str, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
        
        if decoded_token["uid"] != user_id:
            raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        
        logger.info(f"Get profile request for user {user_id}")
        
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
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        logger.error(f"Get profile error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching profile: {str(e)}")

# Update profile endpoint
@app.put("/update_profile")
async def update_profile(request_data: dict, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        decoded_token = auth.verify_id_token(credentials.credentials)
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


