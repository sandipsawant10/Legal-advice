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

app = FastAPI()
security = HTTPBearer()
db = firestore.client()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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
        query = input_data.query.strip().lower()
        doc_name = input_data.doc_name.strip()

        if not query or not doc_name:
            raise HTTPException(status_code=400, detail="Query and doc_name are required")

        # Fetch sections directly from Firestore
        sections_ref = db.collection("users").document(user_id).collection("sections")
        sections_query = sections_ref.where("doc_name", "==", doc_name)
        sections_docs = sections_query.get()
        
        if not sections_docs:
            return {
                "user_id": user_id,
                "query": input_data.query,
                "parsed_query": {},
                "decision": "rejected",
                "amount": 0,
                "justifications": [f"No sections found for document {doc_name}"],
                "references": []
            }

        # Convert section documents to list of sections
        sections = [{"section_id": doc.id, "text": doc.to_dict()["text"]} for doc in sections_docs]

        # Build coverage rules from sections
        coverage_rules = {}
        for section in sections:
            section_text = section["text"].lower()
            
            # Check for exclusions first
            if "not covered" in section_text or "exclude" in section_text:
                exclusion_matches = re.findall(r'(?:not covered|excludes?)[:]?\s*([\w\s,]+?)(?:\.|$)', section_text)
                for match in exclusion_matches:
                    exclusion = match.strip()
                    if exclusion:
                        keywords = set(re.findall(r'\w{3,}', exclusion))
                        coverage_rules[exclusion] = {
                            "keywords": list(keywords),
                            "coverage": False,
                            "amount": 0,
                            "exclusions": [],
                            "section": section
                        }
            
            # Check for coverages
            if "cover" in section_text:
                cover_matches = re.findall(r'(?:covers?|coverage)[:]?\s*([\w\s,]+?)(?:\.|$)', section_text)
                for match in cover_matches:
                    coverage = match.strip()
                    if coverage:
                        keywords = set(re.findall(r'\w{3,}', coverage))
                        coverage_rules[coverage] = {
                            "keywords": list(keywords),
                            "coverage": True,
                            "amount": 0,
                            "exclusions": [],
                            "section": section
                        }

        # Extract query keywords
        query_keywords = set(re.findall(r'\w{3,}', query))
        matched_rule = None
        matched_section = None

        # Match query to rules
        for rule_name, rule in coverage_rules.items():
            if any(kw in query_keywords for kw in rule["keywords"]):
                matched_rule = rule
                matched_section = rule["section"]
                break

        # Prepare response
        if matched_rule:
            decision = "approved" if matched_rule["coverage"] else "rejected"
            amount = matched_rule["amount"]
            justifications = [
                f"{rule_name.capitalize()} is {'covered' if matched_rule['coverage'] else 'not covered'}"
            ]
            references = [{
                "section_id": matched_section["section_id"],
                "text": matched_section["text"]
            }]
        else:
            decision = "rejected"
            amount = 0
            justifications = ["No specific coverage information found."]
            # Include all relevant sections in references
            references = [{
                "section_id": section["section_id"],
                "text": section["text"]
            } for section in sections if any(kw in section["text"].lower() for kw in query_keywords)]

            # If no relevant sections found, include all sections
            if not references:
                references = [{
                    "section_id": section["section_id"],
                    "text": section["text"]
                } for section in sections]

        response = {
            "user_id": user_id,
            "query": input_data.query,
            "parsed_query": {kw: 1 for kw in query_keywords},
            "decision": decision,
            "amount": amount,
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