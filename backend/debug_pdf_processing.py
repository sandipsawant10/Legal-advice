#!/usr/bin/env python3

import tempfile
import os
from document_processor import process_document

def debug_pdf_processing():
    """Debug PDF processing to see what's happening"""
    print("=== PDF Processing Debug ===")
    
    # Create a simple test PDF content
    test_pdf_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Test Document) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000206 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n299\n%%EOF"
    
    # Create a temporary PDF file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(test_pdf_content)
        temp_file_path = temp_file.name
    
    try:
        print(f"Created temporary PDF: {temp_file_path}")
        print(f"File size: {os.path.getsize(temp_file_path)} bytes")
        
        # Test PDF processing
        print("\nTesting PDF processing...")
        sections = process_document(temp_file_path, is_pdf=True, user_id="debug_user", doc_name="debug_test.pdf")
        
        print(f"Sections returned: {len(sections) if sections else 0}")
        if sections:
            for i, section in enumerate(sections):
                print(f"  Section {i+1}: {section}")
        else:
            print("  No sections found!")
            
        # Test with pdfplumber directly
        print("\nTesting pdfplumber directly...")
        import pdfplumber
        try:
            with pdfplumber.open(temp_file_path) as pdf:
                print(f"PDF pages: {len(pdf.pages)}")
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    print(f"  Page {i+1} text: '{text}'")
                    if text:
                        print(f"  Text length: {len(text)}")
        except Exception as e:
            print(f"  pdfplumber error: {e}")
            
    except Exception as e:
        print(f"Error during processing: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Clean up
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
            print(f"\nCleaned up temporary file: {temp_file_path}")

if __name__ == "__main__":
    debug_pdf_processing()