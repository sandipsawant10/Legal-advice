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

app = FastAPI()
security = HTTPBearer()
db = firestore.client()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load spaCy model
nlp = spacy.load("en_core_web_sm")

# Define common insurance terms and their categories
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

# Add custom entity patterns
CUSTOM_ENTITIES = [
    {"label": "AMOUNT", "pattern": [{"LIKE_NUM": True}, {"LOWER": {"IN": ["rs", "inr", "rupees"]}}]},
    {"label": "VEHICLE_TYPE", "pattern": [{"LOWER": {"REGEX": "cc|bike|car|vehicle"}}]},
    {"label": "TIME_PERIOD", "pattern": [{"LOWER": {"IN": ["annual", "monthly", "yearly", "quarterly"]}}]}
]

# Input models
class QueryInput(BaseModel):
    query: str
    doc_name: str

# Health endpoint (secured)
@app.get("/health")
async def health_check(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        auth.verify_id_token(credentials.credentials)
        return {"status": "OK"}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")

# Login endpoint
@app.post("/login")
async def login(input_data: dict):
    try:
        user = auth.create_user(email=input_data["email"], password=input_data["password"])
        return {"uid": user.uid, "email": user.email}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Upload document endpoint (secured)
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # decoded_token = auth.verify_id_token(credentials.credentials)
        # user_id = decoded_token["uid"]
        user_id = "a1D84fME73aMOYgdCrcsgSQX9eH3"
        logger.info(f"Upload request for user {user_id}, doc_name: {doc_name}")
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        sections = process_document(temp_path, is_pdf=True, user_id=user_id, doc_name=doc_name)
         # Store the document with sections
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
    
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        user_id = "a1D84fME73aMOYgdCrcsgSQX9eH3"
        query = input_data.query.strip()
        doc_name = input_data.doc_name.strip()

        # Process query with enhanced NLP
        query_doc = nlp(query.lower())
        
        # Extract entities, dependencies, and key phrases
        query_entities = {ent.text: ent.label_ for ent in query_doc.ents}
        query_noun_chunks = {chunk.text for chunk in query_doc.noun_chunks}
        query_keywords = {
            token.text for token in query_doc 
            if (token.pos_ in ['NOUN', 'VERB', 'ADJ'] and not token.is_stop)
        }
        
        # Add root word and its children
        root = [token for token in query_doc if token.dep_ == 'ROOT'][0]
        query_keywords.update({child.text for child in root.children if not child.is_stop})

        # Get sections from Firestore
        sections_ref = db.collection("users").document(user_id).collection("sections")
        sections_docs = sections_ref.where("doc_name", "==", doc_name).get()
        
        if not sections_docs:
            return {
                "user_id": user_id,
                "query": query,
                "query_intent": [],
                "decision": "unknown",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

        sections = [{"section_id": doc.id, "text": doc.to_dict()["text"]} for doc in sections_docs]
        
        # Enhanced section processing
        relevant_sections = []
        for section in sections:
            section_doc = nlp(section["text"].lower())
            
            # Calculate various similarity scores
            keyword_similarity = len(query_keywords & {token.text for token in section_doc if not token.is_stop})
            vector_similarity = query_doc.similarity(section_doc)
            
            # Extract entities and amounts from section
            section_entities = {ent.text: ent.label_ for ent in section_doc.ents}
            amounts = [
                ent.text for ent in section_doc.ents 
                if ent.label_ in ['MONEY', 'CARDINAL'] and 
                any(c.isdigit() for c in ent.text)
            ]
            
            # Calculate context relevance
            context_score = 0
            for chunk in query_doc.noun_chunks:
                if any(chunk.root.text in sent.text for sent in section_doc.sents):
                    context_score += 1
            
            # Calculate final relevance score
            relevance_score = (
                keyword_similarity * 2 +
                vector_similarity * 5 +
                context_score * 3 +
                len(set(section_entities) & set(query_entities)) * 2
            )
            
            if relevance_score > 0:
                relevant_sections.append({
                    "section": section,
                    "score": relevance_score,
                    "entities": section_entities,
                    "amounts": amounts
                })

        # Sort by relevance
        relevant_sections.sort(key=lambda x: x["score"], reverse=True)

        # Enhanced response generation
        if relevant_sections:
            top_section = relevant_sections[0]
            
            # Extract amount if present
            amount = 0
            if top_section["amounts"]:
                amount_text = top_section["amounts"][0]
                amount = float(''.join(filter(str.isdigit, amount_text)))
            
            # Determine response type and decision
            if "premium" in query_keywords or "cost" in query_keywords:
                decision = "information"
                justifications = [f"Premium amount found: INR {amount}" if amount else "Premium details found"]
            elif "coverage" in query_keywords or "covered" in query_keywords:
                if any(excl in top_section["section"]["text"].lower() for excl in ["not covered", "excluded"]):
                    decision = "rejected"
                    justifications = ["This is specifically excluded from coverage"]
                else:
                    decision = "approved"
                    justifications = ["This is covered under the policy"]
            else:
                decision = "information"
                justifications = ["Found relevant policy information"]

            # Enhanced references with entity highlighting
            references = [{
                "section_id": section["section"]["section_id"],
                "text": section["section"]["text"],
                "relevance": section["score"],
                "entities": section["entities"],
                "amounts": section["amounts"]
            } for section in relevant_sections[:2]]
        else:
            decision = "unknown"
            justifications = ["No relevant information found"]
            references = []

        response = {
            "user_id": user_id,
            "query": query,
            "query_intent": list(query_keywords),
            "extracted_entities": query_entities,
            "noun_phrases": list(query_noun_chunks),
            "decision": decision,
            "amount": amount if 'amount' in locals() else 0,
            "justifications": justifications,
            "references": references
        }

        # Store query and response
        batch = db.batch()
        query_ref = db.collection("users").document(user_id).collection("queries").document()
        batch.set(query_ref, {
            "query": input_data.query,
            "doc_name": doc_name,
            "response": response,
            "timestamp": firestore.SERVER_TIMESTAMP
        })
        batch.commit()

        return response

    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
    
     
# Query history endpoint (secured)
@app.get("/history")
async def get_history(user_id: str, doc_name: str = None, start_date: str = None, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # decoded_token = auth.verify_id_token(credentials.credentials)
        # if decoded_token["uid"] != user_id:
        #     raise HTTPException(status_code=403, detail="Unauthorized access to user data")
        user_id = "a1D84fME73aMOYgdCrcsgSQX9eH3"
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