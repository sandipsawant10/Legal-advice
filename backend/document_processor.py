import re
import pdfplumber
import firebase_admin
from firebase_admin import credentials, firestore
import base64
import os

<<<<<<< HEAD
def get_db():
    """Get Firestore client. Firebase must be initialized first."""
    return firestore.client()
=======
if not firebase_admin._apps:
    cred = credentials.Certificate("firebase_credentials.json")
    firebase_admin.initialize_app(cred)
db = firestore.client()
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06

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

def process_document(document_content, is_pdf=False, user_id="test_user", doc_name="test_doc"):
    """Process document, store PDF and sections in Firestore with splitting for >1 MB."""
    try:
<<<<<<< HEAD
        db = get_db()  # Get Firestore client
        
=======
>>>>>>> 27c8004aea20ee88f0597a50a1df776d331fca06
        if is_pdf:
            file_size_mb = os.path.getsize(document_content) / (1024 * 1024)
            if file_size_mb > 5:
                raise ValueError("PDF exceeds 5 MB limit")
            with pdfplumber.open(document_content) as pdf:
                text = "".join(page.extract_text() or "" for page in pdf.pages)
            with open(document_content, "rb") as f:
                pdf_data = f.read()
                pdf_base64 = base64.b64encode(pdf_data).decode("utf-8")

            if len(pdf_base64) > 1_000_000:
                chunks = split_base64(pdf_base64)
                doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_name)
                doc_ref.set({
                    "name": doc_name,
                    "chunk_count": len(chunks),
                    "uploaded_at": firestore.SERVER_TIMESTAMP
                })
                for i, chunk in enumerate(chunks):
                    chunk_ref = db.collection("users").document(user_id).collection("documents").document(f"{doc_name}_chunk_{i}")
                    chunk_ref.set({
                        "data": chunk,
                        "chunk_index": i,
                        "total_chunks": len(chunks)
                    })
            else:
                doc_ref = db.collection("users").document(user_id).collection("documents").document(doc_name)
                doc_ref.set({
                    "name": doc_name,
                    "data": pdf_base64,
                    "uploaded_at": firestore.SERVER_TIMESTAMP
                })
        else:
            text = document_content
            pdf_base64 = None

        cleaned_text = clean_text(text)

        sections = extract_sections(cleaned_text)

        for section in sections:
            section_ref = db.collection("users").document(user_id).collection("sections").document(section["section_id"])
            section_ref.set({
                "section_id": section["section_id"],
                "text": section["text"],
                "doc_name": doc_name
            })

        return sections
    except Exception as e:
        raise Exception(f"Error processing document: {str(e)}")