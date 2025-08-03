"""
Query processing and NLP logic
"""
import logging
import spacy
from typing import Dict, List, Any, Optional
from utils.constants import (
    COVERAGE_KEYWORDS, EXCLUSION_KEYWORDS, POLICY_TERMS,
    MEDICAL_TERMS
)
from utils.helpers import extract_entities_from_query, extract_amounts_from_text

logger = logging.getLogger(__name__)

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("spaCy model not found. Please install it with: python -m spacy download en_core_web_sm")
    nlp = None

class QueryService:
    """Service class for query processing and analysis"""
    
    @staticmethod
    def analyze_coverage_decision(query: str, entities: Dict[str, Any], relevant_sections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze coverage decision based on extracted entities and relevant sections"""
        
        # Default response structure
        decision_data = {
            "decision": "rejected",
            "amount": 0,
            "confidence": 0.0,
            "justifications": [],
            "clause_references": []
        }
        
        if not relevant_sections:
            decision_data["justifications"] = ["No relevant policy clauses found for this query"]
            return decision_data
        
        # Analyze each relevant section
        coverage_indicators = []
        exclusion_indicators = []
        amount_indicators = []
        
        for section in relevant_sections[:3]:  # Analyze top 3 sections
            section_text = section["section"]["text"].lower()
            
            # Count coverage vs exclusion indicators
            coverage_score = sum(1 for keyword in COVERAGE_KEYWORDS if keyword in section_text)
            exclusion_score = sum(1 for keyword in EXCLUSION_KEYWORDS if keyword in section_text)
            
            if coverage_score > exclusion_score:
                coverage_indicators.append({
                    "section": section["section"],
                    "score": coverage_score,
                    "type": "coverage"
                })
            elif exclusion_score > 0:
                exclusion_indicators.append({
                    "section": section["section"],
                    "score": exclusion_score,
                    "type": "exclusion"
                })
            
            # Look for amount/sum insured information
            amounts = extract_amounts_from_text(section_text)
            amount_indicators.extend(amounts)
        
        # Make decision based on analysis
        if coverage_indicators and len(coverage_indicators) >= len(exclusion_indicators):
            decision_data["decision"] = "approved"
            decision_data["confidence"] = min(0.9, 0.6 + (len(coverage_indicators) * 0.1))
            
            # Set amount if found
            if amount_indicators:
                decision_data["amount"] = max(amount_indicators)  # Take highest amount found
            
            # Build justifications
            justifications = []
            clause_refs = []
            
            for indicator in coverage_indicators[:2]:
                section_text = indicator["section"]["text"]
                justifications.append(f"Coverage confirmed: {section_text[:200]}...")
                clause_refs.append({
                    "clause_id": indicator["section"].get("section_id", "unknown"),
                    "text": section_text,
                    "relevance": "coverage_confirmation"
                })
            
            decision_data["justifications"] = justifications
            decision_data["clause_references"] = clause_refs
            
        elif exclusion_indicators:
            decision_data["decision"] = "rejected"
            decision_data["confidence"] = min(0.9, 0.6 + (len(exclusion_indicators) * 0.1))
            
            justifications = []
            clause_refs = []
            
            for indicator in exclusion_indicators[:2]:
                section_text = indicator["section"]["text"]
                justifications.append(f"Exclusion found: {section_text[:200]}...")
                clause_refs.append({
                    "clause_id": indicator["section"].get("section_id", "unknown"),
                    "text": section_text,
                    "relevance": "exclusion_clause"
                })
            
            decision_data["justifications"] = justifications
            decision_data["clause_references"] = clause_refs
            
        else:
            decision_data["decision"] = "requires_review"
            decision_data["confidence"] = 0.3
            decision_data["justifications"] = [
                "Policy clauses found but decision requires manual review",
                f"Found {len(relevant_sections)} relevant sections but no clear coverage/exclusion indicators"
            ]
            decision_data["clause_references"] = [{
                "clause_id": section["section"].get("section_id", f"section_{i}"),
                "text": section["section"]["text"][:200] + "...",
                "relevance": "requires_review"
            } for i, section in enumerate(relevant_sections[:2])]
        
        return decision_data
    
    @staticmethod
    def find_relevant_sections(query: str, sections: List[Dict[str, Any]], entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Enhanced semantic search to find relevant sections"""
        query_lower = query.lower()
        relevant_sections = []
        
        # Create expanded search terms based on extracted entities
        search_terms = query_lower.split()
        
        # Add related terms based on entities
        if 'procedures' in entities:
            for procedure in entities['procedures']:
                if procedure == 'knee':
                    search_terms.extend(['orthopedic', 'joint', 'ligament', 'meniscus'])
                elif procedure == 'surgery':
                    search_terms.extend(['operation', 'surgical', 'procedure'])
        
        # Enhanced scoring with semantic understanding
        for i, section in enumerate(sections):
            section_text = section.get("text", "").lower()
            score = 0
            
            # Keyword matching with weights
            for term in search_terms:
                if term in section_text:
                    # Higher weight for exact matches
                    score += 2
                    # Bonus for medical terms
                    if term in ['surgery', 'treatment', 'procedure', 'coverage', 'benefit']:
                        score += 1
            
            # Bonus for sections containing policy-relevant terms
            for term in POLICY_TERMS:
                if term in section_text:
                    score += 1
            
            if score > 0:
                relevant_sections.append({
                    "section": section,
                    "score": score
                })
        
        # Sort by relevance score
        relevant_sections.sort(key=lambda x: x["score"], reverse=True)
        return relevant_sections
    
    @staticmethod
    def process_query_simple(user_id: str, query: str, sections: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
        """Enhanced query processing for hackathon requirements"""
        
        # Step 1: Extract entities from query
        extracted_entities = extract_entities_from_query(query)
        
        # Step 2: Enhanced semantic search
        relevant_sections = QueryService.find_relevant_sections(query, sections, extracted_entities)
        
        # Step 3: Analyze coverage decision
        decision_analysis = QueryService.analyze_coverage_decision(query, extracted_entities, relevant_sections)
        
        # Step 4: Build structured response
        response = {
            "user_id": user_id,
            "query": query,
            "extracted_entities": extracted_entities,
            "decision": decision_analysis["decision"],
            "amount": decision_analysis["amount"],
            "confidence": decision_analysis["confidence"],
            "justifications": decision_analysis["justifications"],
            "clause_references": decision_analysis["clause_references"],
            "doc_name": doc_name,
            "processing_summary": {
                "entities_found": len(extracted_entities),
                "relevant_sections": len(relevant_sections),
                "decision_confidence": decision_analysis["confidence"]
            }
        }
        
        # Fallback if no relevant sections found
        if not relevant_sections:
            response.update({
                "decision": "insufficient_information",
                "justifications": [
                    "No relevant policy clauses found for this specific query",
                    "Please provide more specific details or check if the document contains relevant coverage information"
                ],
                "clause_references": []
            })
        
        return response
    
    @staticmethod
    def process_query_with_nlp(user_id: str, query: str, sections: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
        """Enhanced query processing with spaCy"""
        # For now, fall back to simple processing
        # In the future, this could include advanced NLP features
        return QueryService.process_query_simple(user_id, query, sections, doc_name)
    
    @staticmethod
    def process_query(user_id: str, query: str, sections: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
        """Main query processing method"""
        try:
            if nlp:
                return QueryService.process_query_with_nlp(user_id, query, sections, doc_name)
            else:
                return QueryService.process_query_simple(user_id, query, sections, doc_name)
        except Exception as e:
            logger.error(f"Query processing error: {e}")
            return {
                "user_id": user_id,
                "query": query,
                "extracted_entities": {},
                "decision": "error",
                "amount": 0,
                "confidence": 0.0,
                "justifications": [f"Error processing query: {str(e)}"],
                "clause_references": [],
                "doc_name": doc_name,
                "processing_summary": {
                    "entities_found": 0,
                    "relevant_sections": 0,
                    "decision_confidence": 0.0
                }
            }