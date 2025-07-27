from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import auth
from document_processor import process_document

app = FastAPI()
security = HTTPBearer()

# Initialize Firebase
if not firebase_admin._apps:
    cred = firebase_admin.credentials.Certificate("backend/firebase_credentials.json")
    firebase_admin.initialize_app(cred)

# Input models
class QueryInput(BaseModel):
    query: str
    document: str
    doc_name: str  # Added for document naming

class LoginInput(BaseModel):
    email: str
    password: str

# Health endpoint
@app.get("/health")
async def health_check():
    return {"status": "OK"}

# Login endpoint (for testing)
@app.post("/login")
async def login(input_data: LoginInput):
    try:
        user = auth.create_user(email=input_data.email, password=input_data.password)
        return {"uid": user.uid, "email": user.email}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Process query endpoint
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # Verify Firebase token
        token = credentials.credentials
        # For testing purposes, we assume the token is valid.
        decoded_token = auth.verify_id_token(token)
        user_id = decoded_token["uid"]
        # user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"

        query = input_data.query
        document = input_data.document
        doc_name = input_data.doc_name

        if not query or not document or not doc_name:
            raise HTTPException(status_code=400, detail="Query, document, and doc_name are required")

        # Process document
        sections = process_document(document, is_pdf=False, user_id=user_id, doc_name=doc_name)

        # Placeholder response
        response = {
            "user_id": user_id,
            "query": query,
            "parsed_query": {},
            "decision": "rejected",
            "amount": 0,
            "justifications": ["Placeholder: Processing not fully implemented"],
            "references": [{"section_id": s["section_id"], "text": s["text"][:100] + "..."} for s in sections]
        }

        return response
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")