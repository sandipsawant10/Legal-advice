import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

try:
    from services.document_processor import process_document
except ImportError:
    # Try alternative import path
    from document_processor import process_document
import requests
import tempfile

def test_grace_period_matching():
    # Download the document
    url = "https://hackrx.blob.core.windows.net/assets/policy.pdf?sv=2023-01-03&st=2025-07-04T09%3A11%3A24Z&se=2027-07-05T09%3A11%3A00Z&sr=b&sp=r&sig=N4a9OU0w0QXO6AOIBiu4bpl7AXvEZogeT%2FjUHNO7HzQ%3D"
    
    print("Downloading document...")
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    
    # Save to temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        temp_file.write(response.content)
        temp_path = temp_file.name
    
    print(f"Document saved to: {temp_path}")
    
    try:
        # Process document
        print("Processing document...")
        sections = process_document(
            document_content=temp_path,
            is_pdf=True,
            user_id="test_user",
            doc_name="test_document"
        )
        
        print(f"Extracted {len(sections)} sections")
        
        # Test the matching logic
        question = "What is the grace period for premium payment under the National Parivar Mediclaim Plus Policy?"
        question_lower = question.lower()
        
        print(f"\nTesting question: {question}")
        print(f"Question lower: {question_lower}")
        
        # Extract key terms
        key_terms = []
        if "grace period" in question_lower:
            key_terms.extend(["grace", "period", "premium", "payment", "due", "days"])
        
        print(f"Key terms: {key_terms}")
        
        # Score sections
        relevant_sections = []
        for i, section in enumerate(sections):
            section_text = section.get("text", "").lower()
            score = 0
            
            # Count keyword matches
            for term in key_terms:
                if term in section_text:
                    score += 1
                    print(f"Section {i}: Found '{term}' in text")
            
            if score > 0:
                relevant_sections.append((score, i, section))
                print(f"Section {i} scored {score} points")
        
        print(f"\nFound {len(relevant_sections)} relevant sections")
        
        # Sort by relevance
        relevant_sections.sort(key=lambda x: x[0], reverse=True)
        
        # Show top sections
        for score, section_idx, section in relevant_sections[:3]:
            print(f"\n=== Section {section_idx} (Score: {score}) ===")
            section_text = section.get("text", "")
            print(f"Full Text: {section_text}")
            
            # Check for grace period specifically
            if "grace" in section_text.lower() and "period" in section_text.lower():
                print("*** CONTAINS GRACE PERIOD ***")
                
                # Test sentence extraction
                sentences = section_text.split('.')
                print(f"\nSentences in this section:")
                for i, sentence in enumerate(sentences):
                    sentence_lower = sentence.lower()
                    if "grace" in sentence_lower and "period" in sentence_lower:
                        print(f"  Grace period sentence {i}: {sentence.strip()}")
            
            print("="*80)
    
    finally:
        # Clean up
        os.unlink(temp_path)
        print(f"\nCleaned up temp file: {temp_path}")

if __name__ == "__main__":
    test_grace_period_matching()