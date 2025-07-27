from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import auth, firestore
from document_processor import process_document
import os
import shutil

app = FastAPI()
security = HTTPBearer()
db = firestore.client()

# Input models
class QueryInput(BaseModel):
    query: str
    document: str
    doc_name: str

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

# Upload document endpoint
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    print(f"Received file: {file.filename if file else 'None'}, doc_name: {doc_name}")
    try:
        # Verify Firebase token
        token = credentials.credentials
        # decoded_token = auth.verify_id_token(token)
        # user_id = decoded_token["uid"]
        user_id = "qzhAvlGtP5P2ivfyknnasmEQi0N2"

        # Validate file type
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # Save file temporarily
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Process document
        sections = process_document(temp_path, is_pdf=True, user_id=user_id, doc_name=doc_name)

        # Clean up
        os.remove(temp_path)

        return {"user_id": user_id, "doc_name": doc_name, "sections": sections}
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

# Process query endpoint
@app.post("/process_query")
async def process_query(input_data: QueryInput, credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # Verify Firebase token
        token = credentials.credentials
        # decoded_token = auth.verify_id_token(token)
        # user_id = decoded_token["uid"]
        user_id = "qzhAvlGtP5P2ivfyknnasmEQi0N2"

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

        # Store query in Firestore
        query_ref = db.collection("users").document(user_id).collection("queries").document()
        query_ref.set({
            "query": query,
            "doc_name": doc_name,
            "response": response,
            "timestamp": firestore.SERVER_TIMESTAMP
        })

        return response
    except auth.InvalidIdTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")