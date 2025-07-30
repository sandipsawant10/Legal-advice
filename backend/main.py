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
}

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

        # Process query with spaCy
        query_doc = nlp(query.lower())
        
        # Extract important words (nouns, verbs, adjectives)
        query_keywords = {token.text for token in query_doc if token.pos_ in ['NOUN', 'VERB', 'ADJ']}
        
        # Create phrase matcher for insurance terms
        matcher = PhraseMatcher(nlp.vocab)
        for category, terms in INSURANCE_TERMS.items():
            patterns = [nlp(text) for text in terms]
            matcher.add(category, patterns)

        # Find matches in query
        matches = matcher(query_doc)
        query_categories = set()
        for match_id, start, end in matches:
            query_categories.add(nlp.vocab.strings[match_id])

        # Fetch sections
        sections_ref = db.collection("users").document(user_id).collection("sections")
        sections_docs = sections_ref.where("doc_name", "==", doc_name).get()
        
        if not sections_docs:
            return {
                "user_id": user_id,
                "query": query,
                "query_intent": list(query_categories),
                "decision": "unknown",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

        sections = [{"section_id": doc.id, "text": doc.to_dict()["text"]} for doc in sections_docs]
        
        # Process sections with spaCy and find most relevant
        relevant_sections = []
        for section in sections:
            section_doc = nlp(section["text"].lower())
            
            # Check for direct keyword matches
            section_keywords = {token.text for token in section_doc if token.pos_ in ['NOUN', 'VERB', 'ADJ']}
            keyword_overlap = query_keywords & section_keywords
            
            # Check for insurance term category matches
            section_matches = matcher(section_doc)
            section_categories = {nlp.vocab.strings[match_id] for match_id, _, _ in section_matches}
            category_overlap = query_categories & section_categories
            
            # Calculate relevance score
            relevance_score = len(keyword_overlap) + len(category_overlap) * 2
            
            if relevance_score > 0:
                relevant_sections.append({
                    "section": section,
                    "score": relevance_score,
                    "categories": list(section_categories)
                })

        # Sort sections by relevance
        relevant_sections.sort(key=lambda x: x["score"], reverse=True)

        # Determine response based on NLP analysis
        if relevant_sections:
            top_section = relevant_sections[0]
            
            # Check if query is about claims/process
            if "claims" in query_categories:
                decision = "information"
                justifications = ["Found relevant claim process information"]
            # Check if query is about coverage
            elif "coverage" in query_categories:
                # Check for exclusions in the most relevant section
                if "exclusions" in top_section["categories"]:
                    decision = "rejected"
                    justifications = ["This is specifically excluded from coverage"]
                else:
                    decision = "approved"
                    justifications = ["This is covered under the policy"]
            else:
                decision = "information"
                justifications = ["Found relevant policy information"]

            references = [
                {
                    "section_id": section["section"]["section_id"],
                    "text": section["section"]["text"],
                    "relevance": section["score"]
                } for section in relevant_sections[:2]  # Return top 2 most relevant sections
            ]
        else:
            decision = "unknown"
            justifications = ["No relevant information found"]
            references = []

        response = {
            "user_id": user_id,
            "query": query,
            "query_intent": list(query_categories),
            "decision": decision,
            "amount": 0,  # You could extract amounts using NLP patterns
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