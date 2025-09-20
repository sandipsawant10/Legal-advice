import requests
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from document_processor import process_document

def test_document_processing():
    """Test document processing to see what sections are extracted"""
    
    # Download and process the document
    doc_url = "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D"
    
    print("Downloading document...")
    response = requests.get(doc_url)
    if response.status_code == 200:
        print(f"Document downloaded successfully. Size: {len(response.content)} bytes")
        
        # Save the document temporarily
        temp_file = "temp_policy.pdf"
        with open(temp_file, "wb") as f:
            f.write(response.content)
        
        # Process the document
        print("Processing document...")
        sections = process_document(
            document_content=temp_file,
            is_pdf=True,
            user_id="debug_user",
            doc_name="policy.pdf"
        )
        
        # Clean up temp file
        os.remove(temp_file)
        
        print(f"Number of sections extracted: {len(sections)}")
        
        # Look for grace period related content
        grace_sections = []
        for i, section in enumerate(sections):
            text = section.get("text", "").lower()
            if "grace" in text and "period" in text:
                grace_sections.append((i, section))
                print(f"\nSection {i} contains 'grace period':")
                print(f"Full text: {section.get('text', '')}")
                print("="*50)
        
        print(f"\nFound {len(grace_sections)} sections with 'grace period'")
        
        # Look for premium payment related content
        premium_sections = []
        for i, section in enumerate(sections):
            text = section.get("text", "").lower()
            if "premium" in text and "payment" in text:
                premium_sections.append((i, section))
        
        print(f"Found {len(premium_sections)} sections with 'premium payment'")
        
        # Show first few sections
        print("\nFirst 3 sections:")
        for i in range(min(3, len(sections))):
            print(f"\nSection {i}:")
            print(f"Text: {sections[i].get('text', '')[:150]}...")
    
    else:
        print(f"Failed to download document. Status: {response.status_code}")

if __name__ == "__main__":
    test_document_processing()