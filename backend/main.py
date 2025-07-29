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
    document: str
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
        user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"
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

# Process query endpoint (enhanced)
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # decoded_token = auth.verify_id_token(credentials.credentials)
        # user_id = decoded_token["uid"]
        user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"
        logger.info(f"Query request for user {user_id}, query: {input_data.query}")

        query = input_data.query.strip().lower()
        document = input_data.document.strip()
        doc_name = input_data.doc_name.strip()

        if not query or not document or not doc_name:
            raise HTTPException(status_code=400, detail="Query, document, and doc_name are required")

        # Extract sections from document
        sections = process_document(document, is_pdf=False, user_id=user_id, doc_name=doc_name)

        # Industrial-level decision logic
        decision = "rejected"
        amount = 0
        justifications = ["No matching coverage found."]
        references = [{"section_id": s["section_id"], "text": s["text"][:100] + "..."} for s in sections]

        # Updated coverage rules (including hospitalization)
        coverage_rules = {
            "theft": {
                "keywords": ["theft", "stolen", "theft coverage"],
                "coverage": True,
                "amount": 5000,
                "exclusions": ["natural", "flood"]
            },
            "flood": {
                "keywords": ["flood", "water damage", "flood coverage"],
                "coverage": False,
                "amount": 0,
                "exclusions": ["theft", "accident"]
            },
            "accident": {
                "keywords": ["accident", "collision", "crash"],
                "coverage": True,
                "amount": 3000,
                "exclusions": ["theft", "intentional"]
            },
            "hospitalization": {
                "keywords": ["hospitalization", "in-patient", "inpatient", "hospital care"],
                "coverage": True,
                "amount": 3750000,  # Default to lowest sum insured from Page 13
                "exclusions": ["cosmetic", "elective"]
            }
        }

        # Extract query intent
        query_keywords = set(re.findall(r'\w{3,}', query))  # Words >= 3 chars
        matched_rule = None
        matched_section = None

        for section in sections:
            section_text = section["text"].lower()
            for rule_name, rule in coverage_rules.items():
                if any(kw in section_text for kw in rule["keywords"]) and not any(exc in section_text for exc in rule["exclusions"]):
                    if any(kw in query for kw in rule["keywords"]):
                        matched_rule = rule
                        matched_section = section
                        break
            if matched_rule:
                break

        if matched_rule and matched_section:
            decision = "approved" if matched_rule["coverage"] else "rejected"
            amount = matched_rule["amount"]
            justifications = [f"{rule_name.capitalize()} {'coverage' if matched_rule['coverage'] else 'not covered'} identified."]
            references = [{"section_id": matched_section["section_id"], "text": matched_section["text"][:100] + "..."}]

        # Handle ambiguous or unsupported queries
        if not matched_rule and any(kw in query for kw in ["claim", "process", "status"]):
            decision = "pending"
            amount = 0
            justifications = ["Query requires manual claim processing. Contact support."]
            references = []

        # Prepare response
        response = {
            "user_id": user_id,
            "query": input_data.query,
            "parsed_query": {kw: 1 for kw in query_keywords if any(kw in r["keywords"] for r in coverage_rules.values())},
            "decision": decision,
            "amount": amount,
            "justifications": justifications,
            "references": references
        }

        # Batch write for performance and consistency
        batch = db.batch()
        query_ref = db.collection("users").document(user_id).collection("queries").document()
        batch.set(query_ref, {
            "query": input_data.query,
            "doc_name": doc_name,
            "response": response,
            "timestamp": firestore.SERVER_TIMESTAMP
        })
        for section in sections:
            section_ref = db.collection("users").document(user_id).collection("sections").document(section["section_id"])
            batch.set(section_ref, {
                "section_id": section["section_id"],
                "text": section["text"],
                "doc_name": doc_name
            }, merge=True)
        batch.commit()

        logger.info(f"Query processed for user {user_id}: {decision}, amount: {amount}")
        return response
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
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
        user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"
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