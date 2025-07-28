from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import firebase_admin
from firebase_admin import auth, firestore
from document_processor import process_document
import os
import shutil

app = FastAPI()
db = firestore.client()

# Input models
class QueryInput(BaseModel):
    query: str
    document: str
    doc_name: str

# Health endpoint
@app.get("/health")
async def health_check():
    return {"status": "OK"}

# Login endpoint (for testing)
@app.post("/login")
async def login(input_data: dict):
    try:
        user = auth.create_user(email=input_data["email"], password=input_data["password"])
        return {"uid": user.uid, "email": user.email}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Login failed: {str(e)}")

# Upload document endpoint
@app.post("/upload_document")
async def upload_document(file: UploadFile = File(...), doc_name: str = Form(...)):
    user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"  # Replace with your valid UID
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    sections = process_document(temp_path, is_pdf=True, user_id=user_id, doc_name=doc_name)

    os.remove(temp_path)

    return {"user_id": user_id, "doc_name": doc_name, "sections": sections}

# Process query endpoint
@app.post("/process_query")
async def process_query(input_data: QueryInput):
    user_id = "6xs8nVprQFPpkEkURjlJNwWYs593"  # Replace with your valid UID
    query = input_data.query
    document = input_data.document
    doc_name = input_data.doc_name

    if not query or not document or not doc_name:
        raise HTTPException(status_code=400, detail="Query, document, and doc_name are required")

    sections = process_document(document, is_pdf=False, user_id=user_id, doc_name=doc_name)

    response = {
        "user_id": user_id,
        "query": query,
        "parsed_query": {},
        "decision": "rejected",
        "amount": 0,
        "justifications": ["Placeholder: Processing not fully implemented"],
        "references": [{"section_id": s["section_id"], "text": s["text"][:100] + "..."} for s in sections]
    }

    query_ref = db.collection("users").document(user_id).collection("queries").document()
    query_ref.set({
        "query": query,
        "doc_name": doc_name,
        "response": response,
        "timestamp": firestore.SERVER_TIMESTAMP
    })

    return response

# Query history endpoint
@app.get("/history")
async def get_history(user_id: str = "6xs8nVprQFPpkEkURjlJNwWYs593", doc_name: str = None, start_date: str = None):  # Replace with your UID
    try:
        queries_ref = db.collection("users").document(user_id).collection("queries")
        query = queries_ref.order_by("timestamp", direction=firestore.Query.DESCENDING)

        if doc_name:
            query = query.where("doc_name", "==", doc_name)
        if start_date:
            from datetime import datetime
            start_timestamp = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.where("timestamp", ">=", start_timestamp)

        snapshots = query.get()
        history = [doc.to_dict() for doc in snapshots]
        return {"user_id": user_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")