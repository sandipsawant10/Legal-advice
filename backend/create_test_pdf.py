#!/usr/bin/env python3

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import tempfile
import os

def create_test_pdf_with_text():
    """Create a proper PDF with extractable text using reportlab"""
    print("Creating test PDF with extractable text...")
    
    # Create a temporary PDF file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file_path = temp_file.name
    
    # Create PDF with reportlab
    c = canvas.Canvas(temp_file_path, pagesize=letter)
    width, height = letter
    
    # Add some text content
    c.drawString(100, height - 100, "Insurance Policy Document")
    c.drawString(100, height - 130, "1. Coverage Details")
    c.drawString(120, height - 150, "This policy covers medical expenses up to $100,000.")
    c.drawString(100, height - 180, "2. Exclusions")
    c.drawString(120, height - 200, "Pre-existing conditions are not covered.")
    c.drawString(100, height - 230, "3. Premium Information")
    c.drawString(120, height - 250, "Monthly premium: $250")
    
    c.save()
    
    print(f"Created PDF: {temp_file_path}")
    print(f"File size: {os.path.getsize(temp_file_path)} bytes")
    
    return temp_file_path

def test_pdf_with_extractable_text():
    """Test PDF processing with a PDF that has extractable text"""
    print("=== Testing PDF with Extractable Text ===")
    
    try:
        pdf_path = create_test_pdf_with_text()
        
        # Test with pdfplumber directly
        print("\nTesting pdfplumber extraction...")
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            print(f"PDF pages: {len(pdf.pages)}")
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                print(f"  Page {i+1} text: '{text}'")
                if text:
                    print(f"  Text length: {len(text)}")
                    
        # Test document processor
        print("\nTesting document processor...")
        from document_processor import process_document
        sections = process_document(pdf_path, is_pdf=True, user_id="debug_user", doc_name="test_policy.pdf")
        
        print(f"Sections returned: {len(sections) if sections else 0}")
        if sections:
            for i, section in enumerate(sections):
                print(f"  Section {i+1}: {section}")
        else:
            print("  No sections found!")
            
    except ImportError as e:
        print(f"Missing dependency: {e}")
        print("Please install reportlab: pip install reportlab")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up
        if 'pdf_path' in locals() and os.path.exists(pdf_path):
            os.unlink(pdf_path)
            print(f"\nCleaned up: {pdf_path}")

if __name__ == "__main__":
    test_pdf_with_extractable_text()