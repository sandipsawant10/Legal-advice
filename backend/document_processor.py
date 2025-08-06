import re
import pdfplumber
import firebase_admin
from firebase_admin import credentials, db
import base64
import os

def get_db_ref():
    """Get Firebase Realtime Database reference. Firebase must be initialized first."""
    try:
        return db.reference()
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def clean_text(text):
    """Remove OCR noise and generic headers."""
    text = re.sub(r'\b(\w+)( \1)+\b', r'\1', text, flags=re.IGNORECASE)
    text = re.sub(r'Insurance Co\. Ltd\.|GLOBAL HEALTH CARE', '', text, flags=re.IGNORECASE)
    return text.strip()

def extract_sections(text):
    """Split text into numbered sections or paragraphs."""
    sections = []
    lines = text.split('\n')
    current_section = ""
    section_number = None
    section_counter = 1

    for line in lines:
        line = line.strip()
        match = re.match(r'^(\d+)\.\s+(.+)', line)
        if match:
            if current_section:
                sections.append({"section_id": f"clause_{section_number}", "text": current_section.strip()})
            section_number = match.group(1)
            current_section = match.group(2)
        elif line and not re.match(r'^\s*$', line):
            current_section += " " + line
        else:
            if current_section:
                sections.append({"section_id": f"clause_{section_number or section_counter}", "text": current_section.strip()})
                section_counter += 1
                current_section = ""
    if current_section:
        sections.append({"section_id": f"clause_{section_number or section_counter}", "text": current_section.strip()})

    return sections

def split_base64(data, max_size=1_000_000):
    """Split base64 data into chunks < max_size bytes."""
    chunks = []
    for i in range(0, len(data), max_size):
        chunks.append(data[i:i + max_size])
    return chunks

def get_firebase_safe_key(doc_name: str) -> str:
    """Convert document name to Firebase-safe key"""
    # Remove .pdf extension for Firebase key
    firebase_key = doc_name.replace('.pdf', '') if doc_name.endswith('.pdf') else doc_name
    # Remove Firebase-forbidden characters: . # $ [ ] /
    firebase_key = firebase_key.replace('.', '_').replace('#', '_').replace('$', '_').replace('[', '_').replace(']', '_').replace('/', '_')
    return firebase_key

def process_document(document_content, is_pdf=False, user_id="test_user", doc_name="test_doc"):
    """Process document, store PDF and sections in Firebase Realtime Database with splitting for >1 MB."""
    try:
        db_ref = get_db_ref()  # Get Firebase Realtime Database reference
        
        if not db_ref:
            print("Warning: Database not available, processing document without storage")
            # Continue with text processing even if database is not available
        
        # Get Firebase-safe key for database operations
        firebase_safe_key = get_firebase_safe_key(doc_name)
        
        if is_pdf:
            file_size_mb = os.path.getsize(document_content) / (1024 * 1024)
            if file_size_mb > 5:
                raise ValueError("PDF exceeds 5 MB limit")
            with pdfplumber.open(document_content) as pdf:
                text = "".join(page.extract_text() or "" for page in pdf.pages)
            with open(document_content, "rb") as f:
                pdf_data = f.read()
                pdf_base64 = base64.b64encode(pdf_data).decode("utf-8")

            # Store document data in Firebase Realtime Database
            if db_ref:
                try:
                    if len(pdf_base64) > 1_000_000:
                        chunks = split_base64(pdf_base64)
                        doc_ref = db_ref.child("users").child(user_id).child("documents").child(firebase_safe_key)
                        doc_ref.set({
                            "name": doc_name,
                            "chunk_count": len(chunks),
                            "uploaded_at": {"timestamp": "server_timestamp"}
                        })
                        for i, chunk in enumerate(chunks):
                            chunk_ref = db_ref.child("users").child(user_id).child("documents").child(f"{firebase_safe_key}_chunk_{i}")
                            chunk_ref.set({
                                "data": chunk,
                                "chunk_index": i,
                                "total_chunks": len(chunks)
                            })
                    else:
                        doc_ref = db_ref.child("users").child(user_id).child("documents").child(firebase_safe_key)
                        doc_ref.set({
                            "name": doc_name,
                            "data": pdf_base64,
                            "uploaded_at": {"timestamp": "server_timestamp"}
                        })
                except Exception as db_error:
                    print(f"Database storage error: {db_error}")
                    # Continue processing even if database storage fails
        else:
            text = document_content
            pdf_base64 = None

        cleaned_text = clean_text(text)
        sections = extract_sections(cleaned_text)

        # Store sections in Firebase Realtime Database
        if db_ref:
            try:
                for section in sections:
                    # Create Firebase-safe section ID
                    safe_section_id = f"{firebase_safe_key}_{section['section_id']}"
                    section_ref = db_ref.child("users").child(user_id).child("sections").child(safe_section_id)
                    section_ref.set({
                        "section_id": section["section_id"],
                        "text": section["text"],
                        "doc_name": doc_name,
                        "firebase_doc_key": firebase_safe_key
                    })
            except Exception as db_error:
                print(f"Section storage error: {db_error}")
                # Continue processing even if section storage fails

        return sections
    except Exception as e:
        raise Exception(f"Error processing document: {str(e)}")