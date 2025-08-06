"""
Query processing and LLM-based NLP logic with comprehensive question handling
"""
import logging
import json
import re
from typing import Dict, List, Any, Optional
from utils.constants import (
    COVERAGE_KEYWORDS, EXCLUSION_KEYWORDS, POLICY_TERMS,
    MEDICAL_TERMS, QUESTION_PATTERNS, INFORMATIONAL_TOPICS,
    INSURANCE_TERMS
)
from utils.helpers import extract_entities_from_query, extract_amounts_from_text

logger = logging.getLogger(__name__)

# Try to load spaCy model
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except (OSError, ImportError):
    print("spaCy model not found. Please install it with: python -m spacy download en_core_web_sm")
    nlp = None

# Try to load OpenAI for LLM processing
try:
    import openai
    # You would set your API key here
    # openai.api_key = "your-api-key"
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    print("OpenAI not available. Install with: pip install openai")

class QueryService:
    """Enhanced service class for comprehensive LLM-based query processing and analysis"""
    
    @staticmethod
    def extract_entities_with_llm(query: str) -> Dict[str, Any]:
        """Enhanced LLM-based entity extraction for comprehensive question handling"""
        # Start with base extraction
        entities = extract_entities_from_query(query)
        query_lower = query.lower()
        
        # Enhanced medical procedure detection
        medical_context = {
            'cardiac': ['heart surgery', 'bypass', 'angioplasty', 'valve replacement', 'stent', 'pacemaker'],
            'orthopedic': ['knee replacement', 'hip replacement', 'joint surgery', 'fracture treatment', 'arthroscopy'],
            'neurological': ['brain surgery', 'neurosurgery', 'spine surgery', 'stroke treatment'],
            'gastrointestinal': ['appendectomy', 'gallbladder removal', 'hernia repair', 'gastric surgery'],
            'gynecological': ['cesarean', 'hysterectomy', 'ovarian surgery', 'delivery', 'maternity'],
            'urological': ['kidney stone', 'prostate surgery', 'dialysis', 'transplant'],
            'ophthalmological': ['cataract surgery', 'lasik', 'retinal surgery', 'eye treatment'],
            'dental': ['root canal', 'extraction', 'implant', 'orthodontic'],
            'dermatological': ['skin surgery', 'burns treatment', 'plastic surgery'],
            'oncological': ['cancer treatment', 'chemotherapy', 'radiotherapy', 'tumor removal']
        }
        
        procedures = []
        medical_conditions = []
        
        for category, procedure_list in medical_context.items():
            if category in query_lower:
                procedures.append(category)
            for procedure in procedure_list:
                if procedure in query_lower:
                    procedures.append(procedure)
                    if category not in procedures:
                        procedures.append(category)
        
        # Extract specific medical conditions
        condition_patterns = [
            'diabetes', 'hypertension', 'blood pressure', 'cholesterol', 'asthma',
            'arthritis', 'cancer', 'tumor', 'infection', 'allergy', 'fever',
            'pregnancy', 'maternity', 'delivery', 'accident', 'injury', 'trauma'
        ]
        
        for condition in condition_patterns:
            if condition in query_lower:
                medical_conditions.append(condition)
        
        if procedures:
            entities['procedures'] = list(set(procedures))
        if medical_conditions:
            entities['medical_conditions'] = list(set(medical_conditions))
        
        # Enhanced urgency detection
        urgency_levels = {
            'emergency': ['emergency', 'urgent', 'immediate', 'critical', 'life-threatening', 'acute'],
            'planned': ['planned', 'scheduled', 'elective', 'routine', 'regular'],
            'follow_up': ['follow-up', 'post-operative', 'rehabilitation', 'physiotherapy']
        }
        
        for level, indicators in urgency_levels.items():
            if any(indicator in query_lower for indicator in indicators):
                entities['urgency_level'] = level
                break
        
        # Extract insurance-specific terms
        insurance_context = {
            'claim_type': ['cashless', 'reimbursement', 'direct billing', 'pay and claim'],
            'policy_type': ['individual', 'family', 'group', 'employer', 'personal'],
            'coverage_type': ['inpatient', 'outpatient', 'daycare', 'domiciliary', 'ambulance']
        }
        
        for context_type, terms in insurance_context.items():
            for term in terms:
                if term in query_lower:
                    if context_type not in entities:
                        entities[context_type] = []
                    entities[context_type].append(term)
        
        # Extract temporal information
        time_patterns = {
            'waiting_period': r'(\d+)\s*(?:month|months|year|years)\s*(?:waiting|wait|period)',
            'policy_duration': r'(\d+)\s*(?:month|months|year|years)\s*(?:old|policy|duration)',
            'treatment_duration': r'(\d+)\s*(?:day|days|week|weeks|month|months)\s*(?:treatment|stay|hospitalization)'
        }
        
        for time_type, pattern in time_patterns.items():
            matches = re.findall(pattern, query_lower)
            if matches:
                entities[time_type] = [int(match) for match in matches]
        
        # Extract relationship information
        family_relations = ['spouse', 'wife', 'husband', 'child', 'son', 'daughter', 'parent', 'father', 'mother']
        for relation in family_relations:
            if relation in query_lower:
                entities['family_member'] = relation
                break
        
        # Extract policy-specific information
        policy_features = ['sum insured', 'coverage limit', 'deductible', 'co-pay', 'room rent', 'pre-authorization']
        for feature in policy_features:
            if feature in query_lower:
                if 'policy_features' not in entities:
                    entities['policy_features'] = []
                entities['policy_features'].append(feature)
        
        return entities
    
    @staticmethod
    def semantic_similarity_scoring(query: str, section_text: str) -> float:
        """Enhanced semantic similarity calculation for precise PDF content matching with content quality scoring"""
        query_lower = query.lower()
        section_lower = section_text.lower()
        
        # Tokenize and clean
        query_tokens = set(re.findall(r'\b\w+\b', query_lower))
        section_tokens = set(re.findall(r'\b\w+\b', section_lower))
        
        # Remove common stop words for better matching
        stop_words = {'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by'}
        query_tokens = query_tokens - stop_words
        section_tokens = section_tokens - stop_words
        
        # Calculate base Jaccard similarity
        intersection = len(query_tokens.intersection(section_tokens))
        union = len(query_tokens.union(section_tokens))
        jaccard_score = intersection / union if union > 0 else 0
        
        # Enhanced scoring with multiple factors
        score_components = {
            'base_similarity': jaccard_score,
            'medical_term_boost': 0,
            'policy_term_boost': 0,
            'exact_phrase_boost': 0,
            'context_relevance_boost': 0,
            'question_intent_boost': 0,
            'content_quality_boost': 0
        }
        
        # Medical terms boost - higher weight for medical content
        medical_matches = 0
        for term in MEDICAL_TERMS:
            if term in query_lower and term in section_lower:
                medical_matches += 1
                score_components['medical_term_boost'] += 0.15
        
        # Policy terms boost
        policy_matches = 0
        for term in POLICY_TERMS:
            if term in query_lower and term in section_lower:
                policy_matches += 1
                score_components['policy_term_boost'] += 0.1
        
        # Exact phrase matching boost
        query_phrases = QueryService._extract_key_phrases(query_lower)
        for phrase in query_phrases:
            if phrase in section_lower:
                score_components['exact_phrase_boost'] += 0.2
        
        # Context relevance for insurance terms
        for category, terms in INSURANCE_TERMS.items():
            query_has_category = any(term in query_lower for term in terms)
            section_has_category = any(term in section_lower for term in terms)
            if query_has_category and section_has_category:
                score_components['context_relevance_boost'] += 0.1
        
        # Enhanced question intent matching
        question_words = ['what', 'how', 'when', 'where', 'who', 'why', 'which']
        if any(qw in query_lower for qw in question_words):
            # For questions, boost sections that contain explanatory content
            explanatory_indicators = ['procedure', 'process', 'requirement', 'criteria', 'condition', 'coverage']
            if any(indicator in section_lower for indicator in explanatory_indicators):
                score_components['question_intent_boost'] += 0.12
        
        # Query-specific content filtering
        query_intent = QueryService._get_query_intent_for_scoring(query_lower)
        
        # Apply intent-specific penalties for irrelevant content
        if query_intent == "premium_payment":
            # Heavily penalize medical treatment content for payment queries
            medical_treatment_terms = [
                'treatment', 'therapy', 'medical', 'hospital', 'doctor', 'surgery',
                'diagnosis', 'disease', 'illness', 'injury', 'patient', 'consultation',
                'prescription', 'medicine', 'procedure', 'operation', 'examination'
            ]
            medical_content_count = sum(1 for term in medical_treatment_terms if term in section_lower)
            
            # Strong penalty for medical content in payment queries
            if medical_content_count > 5:
                score_components['content_quality_boost'] -= 0.4
            elif medical_content_count > 2:
                score_components['content_quality_boost'] -= 0.2
            
            # Boost payment-specific content
            payment_terms = [
                'premium', 'payment', 'pay', 'cost', 'amount', 'fee', 'due', 'billing',
                'installment', 'renewal', 'mode', 'method', 'schedule', 'grace period'
            ]
            payment_content_count = sum(1 for term in payment_terms if term in section_lower)
            if payment_content_count > 0:
                score_components['content_quality_boost'] += min(payment_content_count * 0.15, 0.4)
        
        # Content quality boost - prioritize actionable content over exclusions
        if any(action_word in query_lower for action_word in ['how to', 'process', 'procedure', 'steps']):
            # Boost sections with actionable content
            actionable_indicators = [
                'submit', 'file', 'contact', 'notify', 'must', 'required', 'within',
                'step', 'procedure', 'process', 'first', 'then', 'next'
            ]
            actionable_count = sum(1 for indicator in actionable_indicators if indicator in section_lower)
            
            # Penalize sections heavy on exclusions for actionable queries
            exclusion_indicators = [
                'exclude', 'not covered', 'exception', 'limitation', 'restriction',
                'shall be excluded', 'not admissible', 'not applicable'
            ]
            exclusion_count = sum(1 for indicator in exclusion_indicators if indicator in section_lower)
            
            # Calculate content quality score
            if actionable_count > 0:
                score_components['content_quality_boost'] += min(actionable_count * 0.1, 0.3)
            
            # Reduce score for exclusion-heavy content when seeking actionable information
            if exclusion_count > actionable_count and exclusion_count > 3:
                score_components['content_quality_boost'] -= min(exclusion_count * 0.05, 0.2)
        
        # For informational queries, boost clear explanatory content
        if any(info_word in query_lower for info_word in ['what is', 'what are', 'explain', 'definition']):
            explanatory_indicators = [
                'means', 'refers to', 'defined as', 'includes', 'comprises',
                'covers', 'benefits', 'features', 'provisions'
            ]
            if any(indicator in section_lower for indicator in explanatory_indicators):
                score_components['content_quality_boost'] += 0.15
        
        # Calculate final weighted score
        final_score = (
            score_components['base_similarity'] * 0.3 +
            min(score_components['medical_term_boost'], 0.3) +
            min(score_components['policy_term_boost'], 0.2) +
            min(score_components['exact_phrase_boost'], 0.4) +
            min(score_components['context_relevance_boost'], 0.3) +
            min(score_components['question_intent_boost'], 0.2) +
            score_components['content_quality_boost']  # Can be positive or negative
        )
        
        return max(0.0, min(final_score, 1.0))  # Ensure score is between 0 and 1
    
    @staticmethod
    def _get_query_intent_for_scoring(query_lower: str) -> str:
        """Quick intent detection for scoring purposes"""
        if any(word in query_lower for word in ['premium', 'payment', 'pay', 'cost', 'amount', 'fee']):
            return "premium_payment"
        elif any(word in query_lower for word in ['claim', 'file', 'submit', 'process']):
            return "claim_process"
        elif any(word in query_lower for word in ['cover', 'coverage', 'benefit', 'include']):
            return "coverage_details"
        elif any(word in query_lower for word in ['hospital', 'network', 'cashless']):
            return "network_hospitals"
        elif any(word in query_lower for word in ['waiting', 'period', 'time']):
            return "waiting_periods"
        else:
            return "general"
    
    @staticmethod
    def _extract_key_phrases(text: str) -> List[str]:
        """Extract key phrases from text for better matching"""
        phrases = []
        
        # Extract noun phrases (2-4 words)
        words = text.split()
        for i in range(len(words) - 1):
            if i + 2 <= len(words):
                phrase = ' '.join(words[i:i+2])
                if len(phrase) > 6:  # Skip very short phrases
                    phrases.append(phrase)
            if i + 3 <= len(words):
                phrase = ' '.join(words[i:i+3])
                if len(phrase) > 10:
                    phrases.append(phrase)
        
        # Extract quoted phrases
        quoted_phrases = re.findall(r'"([^"]*)"', text)
        phrases.extend(quoted_phrases)
        
        return phrases
    
    @staticmethod
    def llm_based_decision_analysis(query: str, entities: Dict[str, Any], relevant_sections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use LLM-like logic to analyze coverage decision"""
        
        decision_data = {
            "decision": "requires_review",
            "amount": 0,
            "confidence": 0.0,
            "justifications": [],
            "clause_references": [],
            "reasoning_steps": []
        }
        
        if not relevant_sections:
            decision_data.update({
                "decision": "insufficient_information",
                "justifications": ["No relevant policy clauses found for this query"],
                "reasoning_steps": ["No matching sections found in policy document"]
            })
            return decision_data
        
        # Analyze policy coverage with sophisticated logic
        coverage_analysis = QueryService._analyze_coverage_logic(query, entities, relevant_sections)
        
        # Update decision based on analysis
        decision_data.update(coverage_analysis)
        
        return decision_data
    
    @staticmethod
    def _analyze_coverage_logic(query: str, entities: Dict[str, Any], relevant_sections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Sophisticated coverage analysis logic"""
        
        # Initialize analysis
        coverage_score = 0
        exclusion_score = 0
        justifications = []
        clause_references = []
        reasoning_steps = []
        
        # Age-based analysis
        if 'age' in entities:
            age = entities['age']
            reasoning_steps.append(f"Analyzing coverage for {age}-year-old individual")
            
            # Typical insurance age restrictions
            if age > 65:
                exclusion_score += 2
                justifications.append("Age over 65 may have coverage limitations")
            elif age < 18:
                exclusion_score += 1
                justifications.append("Minor age may require special coverage considerations")
            else:
                coverage_score += 1
                reasoning_steps.append("Age within standard coverage range")
        
        # Policy duration analysis
        if 'policy_duration_months' in entities:
            duration = entities['policy_duration_months']
            reasoning_steps.append(f"Policy duration: {duration} months")
            
            # Waiting period considerations
            if duration < 12:
                exclusion_score += 2
                justifications.append("Policy is less than 12 months old - waiting periods may apply")
            elif duration >= 24:
                coverage_score += 2
                justifications.append("Policy is well-established (2+ years) - full coverage likely")
            else:
                coverage_score += 1
                reasoning_steps.append("Policy duration supports coverage consideration")
        
        # Procedure-specific analysis
        if 'procedures' in entities:
            procedures = entities['procedures']
            reasoning_steps.append(f"Analyzing procedures: {', '.join(procedures)}")
            
            # Common coverage scenarios
            covered_procedures = ['knee', 'heart', 'emergency', 'accident']
            restricted_procedures = ['cosmetic', 'dental', 'vision']
            
            for procedure in procedures:
                if any(covered in procedure for covered in covered_procedures):
                    coverage_score += 2
                    justifications.append(f"{procedure.title()} surgery is typically covered under medical insurance")
                elif any(restricted in procedure for restricted in restricted_procedures):
                    exclusion_score += 2
                    justifications.append(f"{procedure.title()} procedures may have coverage restrictions")
        
        # Location-based analysis
        if 'location' in entities:
            location = entities['location']
            reasoning_steps.append(f"Treatment location: {location}")
            # Most locations in India should be covered
            coverage_score += 1
            justifications.append(f"Treatment in {location} is within coverage area")
        
        # Pre-existing condition check
        if entities.get('pre_existing'):
            exclusion_score += 3
            justifications.append("Pre-existing conditions may not be covered or have waiting periods")
        
        # Urgency consideration
        if entities.get('urgency') == 'high':
            coverage_score += 1
            justifications.append("Emergency/urgent procedures typically have priority coverage")
        
        # Analyze section content for specific coverage/exclusion clauses
        for section in relevant_sections[:3]:
            section_text = section["section"]["text"].lower()
            
            # Look for coverage indicators
            coverage_matches = sum(1 for keyword in COVERAGE_KEYWORDS if keyword in section_text)
            exclusion_matches = sum(1 for keyword in EXCLUSION_KEYWORDS if keyword in section_text)
            
            if coverage_matches > exclusion_matches:
                coverage_score += coverage_matches
                clause_references.append({
                    "clause_id": section["section"].get("section_id", "unknown"),
                    "text": section["section"]["text"][:300] + "...",
                    "relevance": "coverage_indication",
                    "score": coverage_matches
                })
            elif exclusion_matches > 0:
                exclusion_score += exclusion_matches
                clause_references.append({
                    "clause_id": section["section"].get("section_id", "unknown"), 
                    "text": section["section"]["text"][:300] + "...",
                    "relevance": "exclusion_indication",
                    "score": exclusion_matches
                })
        
        # Make final decision
        total_score = coverage_score - exclusion_score
        confidence = min(0.95, max(0.1, abs(total_score) / 10))
        
        if total_score > 2:
            decision = "approved"
            final_justification = f"Coverage approved based on policy analysis (score: +{total_score})"
        elif total_score < -2:
            decision = "rejected"
            final_justification = f"Coverage denied based on policy restrictions (score: {total_score})"
        else:
            decision = "requires_review"
            final_justification = f"Manual review required - marginal case (score: {total_score})"
        
        justifications.insert(0, final_justification)
        reasoning_steps.append(f"Final decision: {decision} with confidence {confidence:.2f}")
        
        # Extract potential amounts from relevant sections
        amount = 0
        for section in relevant_sections[:2]:
            amounts = extract_amounts_from_text(section["section"]["text"])
            if amounts:
                amount = max(amounts)
                break
        
        return {
            "decision": decision,
            "amount": int(amount) if amount > 0 else 0,
            "confidence": confidence,
            "justifications": justifications,
            "clause_references": clause_references,
            "reasoning_steps": reasoning_steps,
            "analysis_summary": {
                "coverage_score": coverage_score,
                "exclusion_score": exclusion_score,
                "total_score": total_score
            }
        }
    
    
    @staticmethod
    def find_relevant_sections(query: str, sections: List[Dict[str, Any]], entities: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Enhanced semantic search to find relevant sections using advanced scoring"""
        query_lower = query.lower()
        relevant_sections = []
        
        # Create expanded search terms based on extracted entities
        search_terms = set(query_lower.split())
        
        # Add entity-based terms
        if 'procedures' in entities:
            for procedure in entities['procedures']:
                search_terms.add(procedure)
                # Add related medical terms
                if 'knee' in procedure:
                    search_terms.update(['orthopedic', 'joint', 'ligament', 'meniscus', 'arthroscopy'])
                elif 'heart' in procedure:
                    search_terms.update(['cardiac', 'cardiovascular', 'bypass', 'angioplasty'])
                elif 'surgery' in procedure:
                    search_terms.update(['operation', 'surgical', 'procedure', 'treatment'])
        
        # Add age-related terms
        if 'age' in entities:
            age = entities['age']
            if age > 60:
                search_terms.update(['senior', 'elderly', 'age-related'])
            elif age < 25:
                search_terms.update(['young', 'student'])
        
        # Enhanced scoring with multiple factors
        for i, section in enumerate(sections):
            section_text = section.get("text", "").lower()
            
            # Calculate semantic similarity
            semantic_score = QueryService.semantic_similarity_scoring(query, section_text)
            
            # Keyword matching with enhanced weights
            keyword_score = 0
            for term in search_terms:
                if term in section_text:
                    # Base score for presence
                    keyword_score += 1
                    
                    # Bonus for medical/insurance terms
                    if term in MEDICAL_TERMS:
                        keyword_score += 2
                    elif term in POLICY_TERMS:
                        keyword_score += 1.5
                    
                    # Context bonus - higher score if term appears in important contexts
                    if any(context in section_text for context in ['covered', 'benefit', 'eligible']):
                        keyword_score += 1
            
            # Policy relevance score
            policy_score = 0
            for term in POLICY_TERMS:
                if term in section_text:
                    policy_score += 0.5
            
            # Coverage/exclusion indicators
            coverage_indicators = sum(1 for keyword in COVERAGE_KEYWORDS if keyword in section_text)
            exclusion_indicators = sum(1 for keyword in EXCLUSION_KEYWORDS if keyword in section_text)
            relevance_score = coverage_indicators + exclusion_indicators
            
            # Combine all scores
            total_score = (semantic_score * 10) + keyword_score + policy_score + relevance_score
            
            if total_score > 0.5:  # Lower threshold for better recall
                relevant_sections.append({
                    "section": section,
                    "score": total_score,
                    "semantic_score": semantic_score,
                    "keyword_score": keyword_score,
                    "relevance_score": relevance_score
                })
        
        # Sort by total relevance score
        relevant_sections.sort(key=lambda x: x["score"], reverse=True)
        return relevant_sections
    
    @staticmethod
    def process_query_enhanced(user_id: str, query: str, sections: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
        """Enhanced LLM-style query processing"""
        
        # Step 1: Enhanced entity extraction
        extracted_entities = QueryService.extract_entities_with_llm(query)
        
        # Step 2: Determine query type
        query_type = QueryService._determine_query_type(query, extracted_entities)
        
        # Step 3: Advanced semantic search for relevant sections  
        relevant_sections = QueryService.find_relevant_sections(query, sections, extracted_entities)
        
        # Step 4: Process based on query type
        if query_type == 'informational':
            decision_analysis = QueryService.process_informational_query(query, extracted_entities, relevant_sections)
        else:
            # Coverage decision analysis
            decision_analysis = QueryService.llm_based_decision_analysis(query, extracted_entities, relevant_sections)
        
        # Step 5: Generate query intent keywords
        query_intent = QueryService._extract_query_intent(query, extracted_entities)
        
        # Step 6: Build enhanced structured response
        response = {
            "user_id": user_id,
            "query": query,
            "query_type": query_type,
            "extracted_entities": extracted_entities,
            "query_intent": query_intent,
            "decision": decision_analysis["decision"],
            "amount": decision_analysis["amount"],
            "confidence": decision_analysis["confidence"],
            "justifications": decision_analysis["justifications"],
            "reasoning_steps": decision_analysis.get("reasoning_steps", []),
            "references": [
                {
                    "text": ref["text"],
                    "section_id": ref["clause_id"],
                    "relevance": ref.get("score", ref.get("relevance", 0.5)),
                    "type": ref.get("type", "standard")
                } for ref in decision_analysis["clause_references"]
            ],
            "doc_name": doc_name,
            "timestamp": QueryService._get_timestamp(),
            "processing_summary": {
                "entities_found": len(extracted_entities),
                "relevant_sections": len(relevant_sections),
                "decision_confidence": decision_analysis["confidence"],
                "analysis_type": f"llm_enhanced_{query_type}",
                "query_type": query_type
            }
        }
        
        # Add fallback handling
        if not relevant_sections:
            if query_type == 'informational':
                response.update({
                    "decision": "information",
                    "justifications": [
                        "The requested information was not found in the uploaded policy document",
                        "This may be because the information is in a different section or document",
                        "Try rephrasing your question or check if you have the correct policy document uploaded"
                    ],
                    "references": [],
                    "reasoning_steps": [
                        f"Analyzed query as informational request: '{query}'",
                        "Searched document sections for relevant content",
                        "No matching information found in the policy document"
                    ]
                })
            else:
                response.update({
                    "decision": "insufficient_information",
                    "justifications": [
                        "No relevant policy clauses found for this specific coverage query",
                        "The document may not contain coverage information for the requested scenario",
                        "Please try rephrasing your query with more specific medical or insurance terms"
                    ],
                    "references": [],
                    "reasoning_steps": [
                        "Analyzed document sections for relevant content",
                        "No matching clauses found for the given query parameters",
                        "Recommend manual review or document verification"
                    ]
                })
        
        return response
    
    @staticmethod
    def _extract_query_intent(query: str, entities: Dict[str, Any]) -> List[str]:
        """Extract intent keywords from query"""
        intent_keywords = []
        query_lower = query.lower()
        
        # Add extracted entity values as intent
        for key, value in entities.items():
            if isinstance(value, str):
                intent_keywords.append(value)
            elif isinstance(value, list):
                intent_keywords.extend(value)
            elif isinstance(value, (int, float)):
                intent_keywords.append(str(value))
        
        # Add context-based intents
        if any(word in query_lower for word in ['cover', 'coverage', 'covered']):
            intent_keywords.append('coverage_inquiry')
        if any(word in query_lower for word in ['claim', 'file', 'process']):
            intent_keywords.append('claim_process')
        if any(word in query_lower for word in ['amount', 'cost', 'price', 'premium']):
            intent_keywords.append('cost_inquiry')
        if any(word in query_lower for word in ['emergency', 'urgent', 'immediate']):
            intent_keywords.append('emergency_care')
        
        return list(set(intent_keywords))
    
    @staticmethod
    def _determine_query_type(query: str, entities: Dict[str, Any]) -> str:
        """Enhanced query type determination to handle ALL possible question types"""
        query_lower = query.lower()
        
        # Strong informational indicators that should override other patterns
        strong_informational_patterns = [
            # Direct question words at start
            'what is', 'what are', 'what does', 'what means', 'define', 'definition',
            'explain', 'meaning', 'purpose', 'describe', 'tell me about',
            
            # How questions  
            'how to', 'how do i', 'how can i', 'how much is', 'process to', 'steps to', 'procedure for',
            'way to', 'method to', 'approach to', 'instructions', 'guide',
            
            # When questions
            'when to', 'when should', 'when can', 'timing', 'deadline', 'time limit',
            'duration', 'period for', 'schedule',
            
            # Where questions
            'where to', 'where can', 'which hospital', 'location', 'place to',
            'address', 'contact', 'nearest',
            
            # Who questions
            'who can', 'who is eligible', 'eligibility', 'criteria', 'requirements',
            'qualification', 'who qualifies',
            
            # Why questions
            'why is', 'why does', 'reason for', 'purpose of', 'rationale',
            'justification', 'basis for'
        ]
        
        # Check for strong informational patterns first
        for pattern in strong_informational_patterns:
            if query_lower.startswith(pattern) or f" {pattern}" in f" {query_lower}":
                return 'informational'
        
        # Specific informational question patterns
        informational_question_patterns = [
            # Coverage information questions (asking about general coverage, not personal scenarios)
            'is.*covered', 'are.*covered', 'does.*cover', 'what.*covered',
            'which.*covered', 'coverage for', 'treatment.*covered',
            
            # When these are general questions, not personal scenarios
            'what happens if', 'what is the process', 'what are the steps',
            'how much does', 'what documents', 'which documents'
        ]
        
        # Check if it's a general informational question about coverage
        for pattern in informational_question_patterns:
            if re.search(pattern, query_lower):
                # But check if it has personal context (my, I, me, specific age/location)
                personal_indicators = ['my ', ' my ', 'i ', ' i ', ' me ', 'myself']
                personal_details = entities.get('age') or entities.get('location') or entities.get('policy_duration_months')
                
                has_personal_context = (
                    any(indicator in query_lower for indicator in personal_indicators) or
                    personal_details is not None
                )
                
                if not has_personal_context:
                    return 'informational'
        
        # Coverage decision patterns (specific scenarios)
        coverage_decision_patterns = [
            # Personal coverage checks
            'covered for my', 'eligible for my', 'my treatment', 'my condition',
            'my surgery', 'my medication', 'my hospitalization',
            'can i claim', 'will i get', 'am i covered', 'will insurance pay',
            
            # Amount-related decisions with personal context
            'how much will i get', 'what amount will', 'coverage amount for my',
            'sum insured for my', 'benefit amount for'
        ]
        
        # Check for coverage decision patterns
        for pattern in coverage_decision_patterns:
            if pattern in query_lower:
                return 'coverage_decision'
        
        # Context-based detection with more sophisticated logic
        # If query contains personal details AND is not clearly informational, likely coverage decision
        has_personal_details = (
            entities.get('age') or entities.get('procedures') or entities.get('location') or 
            entities.get('medical_conditions') or entities.get('amounts') or entities.get('policy_duration_months')
        )
        
        if has_personal_details:
            # Check if it starts with clear informational words
            info_starters = ['what', 'how', 'when', 'where', 'who', 'why', 'explain', 'define', 'describe']
            starts_with_info = any(query_lower.startswith(starter) for starter in info_starters)
            
            # If it has personal details but starts with informational words, 
            # it's likely asking for information about that scenario
            if starts_with_info:
                return 'informational'
            else:
                # Personal details without informational starter = coverage decision
                return 'coverage_decision'
        
        # Topic-based classification for general informational queries
        informational_topics = [
            'claim process', 'documentation', 'waiting period', 'network hospital',
            'premium', 'renewal', 'eligibility criteria', 'policy features',
            'exclusions', 'benefits', 'terms and conditions', 'customer service',
            'contact', 'procedure', 'process', 'settlement'
        ]
        
        if any(topic in query_lower for topic in informational_topics):
            return 'informational'
        
        # Default logic: if it's a question word, likely informational
        question_starters = ['what', 'how', 'when', 'where', 'who', 'why', 'which', 'is', 'are', 'can', 'will', 'does']
        if any(query_lower.startswith(starter) for starter in question_starters):
            return 'informational'
        
        # If none of the above, and has entities suggesting a scenario, it's coverage decision
        if has_personal_details:
            return 'coverage_decision'
        
        # Final default to informational for general questions
        return 'informational'
    
    @staticmethod
    def process_informational_query(query: str, entities: Dict[str, Any], relevant_sections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Enhanced processing for informational queries with comprehensive PDF-sourced answers"""
        
        query_lower = query.lower()
        query_intent = QueryService._analyze_information_intent(query_lower)
        
        if not relevant_sections:
            # Enhanced fallback response with specific guidance
            fallback_guidance = QueryService._create_fallback_guidance(query_lower, query_intent)
            
            return {
                "decision": "information",
                "amount": 0,
                "confidence": 0.6,  # Increased confidence for helpful fallback
                "justifications": fallback_guidance["justifications"],
                "reasoning_steps": fallback_guidance["reasoning_steps"],
                "clause_references": [],
                "query_intent_analysis": query_intent,
                "suggested_alternatives": fallback_guidance.get("alternatives", []),
                "response_type": "helpful_fallback"
            }
        
        # Analyze query intent to provide targeted information
        reasoning_steps = [f"Identified informational query about: {query_intent}"]
        
        # Extract comprehensive information from relevant sections
        informational_content = []
        clause_references = []
        
        # Process sections by relevance and extract targeted information
        processed_sections = 0
        for section in relevant_sections[:5]:  # Top 5 most relevant sections
            section_text = section["section"]["text"]
            section_id = section["section"].get("section_id", f"section_{processed_sections + 1}")
            relevance_score = section.get("score", 1.0)
            
            # Extract specific information based on query intent
            extracted_info = QueryService._extract_targeted_information(
                section_text, query_intent, query_lower
            )
            
            if extracted_info:
                informational_content.append(
                    f"From Policy Section {section_id} (Relevance: {relevance_score:.1f}): {extracted_info}"
                )
                
                clause_references.append({
                    "clause_id": section_id,
                    "text": section_text,
                    "relevance": relevance_score,
                    "type": "informational",
                    "extracted_info": extracted_info
                })
                processed_sections += 1
        
        reasoning_steps.extend([
            f"Found {len(relevant_sections)} relevant policy sections",
            f"Processed {processed_sections} sections for detailed information extraction",
            "Extracted precise information from policy documents based on query context"
        ])
        
        # If no targeted information was extracted, provide general section content
        if not informational_content:
            for section in relevant_sections[:3]:
                section_text = section["section"]["text"]
                section_id = section["section"].get("section_id", "unknown")
                
                # Provide a clean excerpt from the section
                excerpt = QueryService._create_clean_excerpt(section_text, 300)
                informational_content.append(
                    f"From Policy Section {section_id}: {excerpt}"
                )
                
                clause_references.append({
                    "clause_id": section_id,
                    "text": section_text,
                    "relevance": section.get("score", 1.0),
                    "type": "general_information"
                })
        
        # Add comprehensive context if available
        if informational_content:
            contextual_summary = QueryService._create_contextual_summary(query_intent, informational_content)
            if contextual_summary:
                informational_content.insert(0, contextual_summary)
        else:
            # If no specific content extracted, provide enhanced general guidance
            enhanced_guidance = QueryService._create_enhanced_guidance(query_intent, relevant_sections)
            informational_content.extend(enhanced_guidance)
        
        # Determine confidence based on relevance and content quality
        avg_relevance = sum(ref.get("relevance", 0) for ref in clause_references) / len(clause_references) if clause_references else 0
        
        # Enhanced confidence calculation
        content_quality_bonus = 0.2 if len(informational_content) >= 3 else 0.1
        confidence = min(0.95, max(0.4, avg_relevance * 0.6 + content_quality_bonus + (len(informational_content) * 0.05)))
        
        return {
            "decision": "information",
            "amount": 0,
            "confidence": confidence,
            "justifications": informational_content,
            "reasoning_steps": reasoning_steps,
            "clause_references": clause_references,
            "query_intent_analysis": query_intent
        }
    
    @staticmethod
    def _create_fallback_guidance(query_lower: str, intent: str) -> Dict[str, Any]:
        """Create helpful fallback guidance when specific information isn't found"""
        
        fallback_responses = {
            "claim_process": {
                "justifications": [
                    "The specific claim filing process steps were not found in the uploaded policy document.",
                    "Standard claim process typically involves: (1) Immediate notification to insurance company (within 24-48 hours for emergencies), (2) Collect required documents: discharge summary, original bills, medical certificates, policy copy, ID proof, (3) Fill and submit claim form with all supporting documents, (4) Follow up on claim status.",
                    "For cashless treatment: Get pre-authorization from network hospitals before admission. For reimbursement claims: Pay bills first, then submit claim documents within specified time limit (usually 30-90 days).",
                    "Always keep original receipts and get proper medical certificates. Submit claims as soon as possible to avoid delays."
                ],
                "reasoning_steps": [
                    "Searched for claim process information in policy document",
                    "No specific claim procedures found in available sections",
                    "Provided comprehensive claim process guidance based on standard insurance practices"
                ],
                "alternatives": [
                    "Try: 'What documents are required for claims?'",
                    "Try: 'What is the claim settlement time?'", 
                    "Try: 'How to contact customer service?'",
                    "Try: 'How to get cashless treatment?'"
                ]
            },
            "documentation": {
                "justifications": [
                    "Specific document requirements were not found in the uploaded policy document.",
                    "Typical insurance claim documents include: Discharge summary, original medical bills, doctor's certificates, policy copy, ID proof, and claim form.",
                    "The exact documentation requirements may vary by claim type and insurance provider. Please refer to your complete policy document or contact customer service."
                ],
                "reasoning_steps": [
                    "Searched for documentation requirements in policy sections",
                    "No specific document lists found in available content",
                    "Provided standard documentation guidance"
                ],
                "alternatives": [
                    "Try: 'What is the claim settlement process?'",
                    "Try: 'How to get cashless treatment?'"
                ]
            },
            "network_hospitals": {
                "justifications": [
                    "Network hospital information was not found in the uploaded policy document.",
                    "Network hospitals are healthcare providers that have tie-ups with your insurance company for cashless treatment.",
                    "To find network hospitals, check your insurance company's website, mobile app, or contact customer service with your policy number."
                ],
                "reasoning_steps": [
                    "Searched for network hospital information",
                    "No hospital network details found in policy document",
                    "Provided guidance on how to find network hospital information"
                ],
                "alternatives": [
                    "Try: 'What is cashless treatment?'",
                    "Try: 'How to get pre-authorization?'"
                ]
            },
            "premium_payment": {
                "justifications": [
                    "Specific premium payment information was not found in the uploaded policy document.",
                    "Generally, insurance premiums can be paid through multiple modes: online banking, mobile banking, credit/debit cards, net banking, UPI, bank transfer (NEFT/RTGS), cheque, or demand draft.",
                    "Most insurance policies offer flexible payment options including annual, half-yearly, quarterly, or monthly installments. Check with your insurance provider for specific payment methods and schedules.",
                    "Important: Pay premiums before the due date to avoid policy lapse. Most policies provide a grace period (usually 15-30 days) after the due date."
                ],
                "reasoning_steps": [
                    "Searched for premium payment information in policy document",
                    "No specific payment procedures found in available sections", 
                    "Provided standard premium payment guidance based on common insurance practices"
                ],
                "alternatives": [
                    "Try: 'What is the premium amount?'",
                    "Try: 'What is the grace period for premium payment?'",
                    "Try: 'How to renew my policy?'",
                    "Check your policy schedule for exact premium amounts and due dates"
                ]
            },
            "contact_info": {
                "justifications": [
                    "Contact information was not found in the uploaded policy document.",
                    "Insurance company contact details are usually printed on your policy document, ID card, or available on their official website.",
                    "Look for customer service numbers, email addresses, or branch office details in your complete policy documentation."
                ],
                "reasoning_steps": [
                    "Searched for contact information in policy content",
                    "No contact details found in available sections",
                    "Provided guidance on where to find contact information"
                ]
            }
        }
        
        # Default fallback for unrecognized intents
        default_fallback = {
            "justifications": [
                "The requested information was not found in the uploaded policy document.",
                "This could mean the information is in a different section, requires multiple documents, or uses different terminology.",
                "Try rephrasing your question with more specific terms from your policy, or upload additional policy documents if available."
            ],
            "reasoning_steps": [
                f"Analyzed query about: {intent}",
                "Searched all available policy sections",
                "No matching information found in document content"
            ],
            "alternatives": [
                "Try using specific terms from your policy document",
                "Try broader questions about policy features or benefits"
            ]
        }
        
        return fallback_responses.get(intent, default_fallback)
    
    @staticmethod
    def _create_contextual_summary(intent: str, content_list: List[str]) -> str:
        """Create a contextual summary based on the query intent and extracted content"""
        
        if intent == "claim_process" and len(content_list) > 1:
            return "📋 Claim Filing Summary: Based on your policy document, here are the key steps and requirements for filing insurance claims:"
        
        elif intent == "documentation" and len(content_list) > 0:
            return "📄 Document Requirements: According to your policy, the following documentation guidelines apply:"
        
        elif intent == "waiting_periods" and len(content_list) > 0:
            return "⏱️ Waiting Period Information: Your policy specifies the following waiting periods:"
        
        elif intent == "coverage_details" and len(content_list) > 0:
            return "🏥 Coverage Information: Your policy provides the following coverage details:"
        
        elif intent == "network_hospitals" and len(content_list) > 0:
            return "🏥 Network Provider Information: Regarding healthcare providers and cashless facilities:"
        
        elif intent == "exclusions" and len(content_list) > 0:
            return "⚠️ Important Exclusions: Your policy specifies the following exclusions and limitations:"
        
        return ""  # No summary for other intents
    
    @staticmethod
    def _create_enhanced_guidance(intent: str, relevant_sections: List[Dict[str, Any]]) -> List[str]:
        """Create enhanced guidance when specific information extraction fails"""
        
        if not relevant_sections:
            return []
        
        enhanced_guidance = []
        
        # Extract general information from sections even if specific patterns don't match
        for section in relevant_sections[:2]:
            section_text = section["section"]["text"]
            section_id = section["section"].get("section_id", "policy_section")
            
            # Create a meaningful excerpt from the section
            excerpt = QueryService._create_clean_excerpt(section_text, 200)
            if excerpt and len(excerpt) > 50:
                enhanced_guidance.append(
                    f"Based on {section_id}: {excerpt}"
                )
        
        # Add intent-specific guidance
        if intent == "claim_process" and enhanced_guidance:
            enhanced_guidance.append(
                "💡 Tip: Look for specific claim procedures, required documents, and timelines in your complete policy document."
            )
        elif intent == "coverage_details" and enhanced_guidance:
            enhanced_guidance.append(
                "💡 Tip: Check your policy schedule for exact coverage amounts and benefit details."
            )
        elif intent == "network_hospitals" and enhanced_guidance:
            enhanced_guidance.append(
                "💡 Tip: Contact customer service or check the insurance company's website for the most current network hospital list."
            )
        
        return enhanced_guidance
    
    @staticmethod
    def _analyze_information_intent(query_lower: str) -> str:
        """Enhanced analysis of query intent for comprehensive categorization"""
        
        # Multiple pattern matching for comprehensive intent detection
        intent_patterns = {
            "claim_process": [
                "claim", "file", "submit", "process", "procedure", "steps", "how to claim",
                "claim settlement", "claim form", "claim procedure", "filing claim",
                "reimbursement process", "cashless claim", "claim approval", "claim rejection"
            ],
            "documentation": [
                "documents", "papers", "certificates", "reports", "bills", "receipts",
                "medical certificate", "discharge summary", "investigation reports",
                "prescription", "bills required", "document list", "proof required"
            ],
            "waiting_periods": [
                "waiting", "period", "wait", "initial", "cooling", "observation",
                "waiting time", "pre-existing", "waiting clause", "initial waiting"
            ],
            "coverage_details": [
                "cover", "benefit", "included", "treatment", "surgery", "procedure covered",
                "what is covered", "coverage amount", "benefit amount", "sum insured",
                "room rent", "icu charges", "consultation fees", "diagnostic tests"
            ],
            "exclusions": [
                "not covered", "exclude", "exclusion", "limitation", "restrict",
                "what is not covered", "excluded conditions", "policy exclusions",
                "permanent exclusion", "specific exclusion"
            ],
            "network_hospitals": [
                "network", "hospital", "cashless", "empanelled", "tie-up", "provider",
                "network hospital", "cashless facility", "empanelled hospital",
                "preferred provider", "hospital list", "nearby hospital"
            ],
            "premium_payment": [
                "premium", "payment", "pay", "amount", "installment", "due date",
                "premium amount", "payment mode", "grace period", "premium due",
                "renewal premium", "payment schedule"
            ],
            "pre_authorization": [
                "pre-auth", "preauth", "authorization", "approval", "prior approval",
                "pre-authorization", "treatment approval", "cashless approval",
                "planned treatment", "surgery approval"
            ],
            "maternity_benefits": [
                "maternity", "pregnancy", "delivery", "newborn", "prenatal", "postnatal",
                "maternity benefit", "pregnancy cover", "delivery charges",
                "newborn coverage", "maternity waiting period"
            ],
            "contact_info": [
                "contact", "phone", "email", "address", "customer service", "helpline",
                "toll free", "branch", "office", "support", "customer care"
            ],
            "policy_terms": [
                "term", "condition", "clause", "definition", "meaning", "what is",
                "policy term", "medical term", "insurance term", "policy period",
                "renewal", "lapse", "grace period"
            ],
            "emergency_procedures": [
                "emergency", "urgent", "accident", "ambulance", "emergency treatment",
                "critical care", "emergency contact", "emergency procedure",
                "accident coverage", "emergency evacuation"
            ]
        }
        
        # Count matches for each intent category
        intent_scores = {}
        total_words = len(query_lower.split())
        
        for intent, patterns in intent_patterns.items():
            score = 0
            for pattern in patterns:
                if pattern in query_lower:
                    # Weight longer patterns more heavily
                    pattern_weight = len(pattern.split())
                    score += pattern_weight * 2
            
            # Normalize by query length to handle both short and long queries
            normalized_score = score / max(total_words, 1) if total_words > 0 else 0
            intent_scores[intent] = normalized_score
        
        # Find the highest scoring intent
        if intent_scores:
            best_intent = max(intent_scores.items(), key=lambda x: x[1])
            if best_intent[1] > 0.1:  # Minimum threshold for intent detection
                return best_intent[0]
        
        # Fallback: Try to detect question type by structure
        question_indicators = {
            "what": ["coverage_details", "policy_terms"],
            "how": ["claim_process", "pre_authorization"],
            "which": ["documentation", "network_hospitals"],
            "when": ["waiting_periods", "premium_payment"],
            "where": ["network_hospitals", "contact_info"],
            "why": ["exclusions", "policy_terms"]
        }
        
        for indicator, possible_intents in question_indicators.items():
            if query_lower.startswith(indicator):
                # Check which possible intent matches best with the content
                for intent in possible_intents:
                    if any(pattern in query_lower for pattern in intent_patterns.get(intent, [])):
                        return intent
                return possible_intents[0]  # Default to first option
        
        return "general_information"
    
    @staticmethod
    def _extract_targeted_information(section_text: str, intent: str, query_lower: str) -> str:
        """Extract specific information from section based on query intent with prioritized content"""
        section_lower = section_text.lower()
        
        # Intent-specific extraction logic with better content prioritization
        if intent == "claim_process":
            # Look for actionable steps, procedures, timelines - prioritize clear instructions
            process_keywords = [
                "submit", "file", "claim", "procedure", "steps", "process", "notify", 
                "contact", "within", "days", "documents required", "how to", "must",
                "deadline", "timeline", "admission", "discharge", "hospital"
            ]
            
            # Check if this section contains actionable claim information
            keyword_matches = sum(1 for keyword in process_keywords if keyword in section_lower)
            
            if keyword_matches >= 3:  # High relevance for claim process
                # Extract the most actionable parts
                sentences = section_text.split('.')
                actionable_sentences = []
                
                for sentence in sentences:
                    sentence_lower = sentence.lower().strip()
                    if any(action_word in sentence_lower for action_word in [
                        "submit", "file", "notify", "contact", "must", "required", 
                        "within", "deadline", "steps", "procedure"
                    ]) and len(sentence.strip()) > 20:
                        actionable_sentences.append(sentence.strip())
                
                if actionable_sentences:
                    return '. '.join(actionable_sentences[:3]) + '.'
                else:
                    return QueryService._create_clean_excerpt(section_text, 250)
        
        elif intent == "documentation":
            # Look for document lists, requirements - prioritize specific document names
            doc_keywords = ["documents", "required", "submit", "attach", "provide", "certificate", "bills", "receipts", "forms"]
            
            if any(keyword in section_lower for keyword in doc_keywords):
                # Extract document-specific information
                sentences = section_text.split('.')
                doc_sentences = []
                
                for sentence in sentences:
                    if any(doc_word in sentence.lower() for doc_word in doc_keywords):
                        doc_sentences.append(sentence.strip())
                
                if doc_sentences:
                    return '. '.join(doc_sentences[:3]) + '.'
                else:
                    return QueryService._create_clean_excerpt(section_text, 200)
        
        elif intent == "waiting_periods":
            # Look for specific time periods and waiting information
            if any(keyword in section_lower for keyword in ["waiting", "period", "month", "days", "year"]):
                # Extract time-specific information
                sentences = section_text.split('.')
                time_sentences = []
                
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    if any(time_word in sentence_lower for time_word in ["waiting", "period", "month", "days", "within", "after"]):
                        time_sentences.append(sentence.strip())
                
                if time_sentences:
                    return '. '.join(time_sentences[:2]) + '.'
                else:
                    return QueryService._create_clean_excerpt(section_text, 200)
        
        elif intent == "coverage_details":
            # Look for what's covered, benefits, inclusions
            coverage_keywords = ["cover", "benefit", "include", "eligible", "payable", "treatment", "expenses"]
            
            if any(keyword in section_lower for keyword in coverage_keywords):
                # Prioritize positive coverage statements over exclusions
                sentences = section_text.split('.')
                coverage_sentences = []
                
                for sentence in sentences:
                    sentence_lower = sentence.lower()
                    # Avoid exclusion-heavy content
                    if (any(cov_word in sentence_lower for cov_word in coverage_keywords) and
                        not any(excl_word in sentence_lower for excl_word in ["exclude", "not covered", "exception", "limitation"])):
                        coverage_sentences.append(sentence.strip())
                
                if coverage_sentences:
                    return '. '.join(coverage_sentences[:3]) + '.'
                else:
                    return QueryService._create_clean_excerpt(section_text, 250)
        
        elif intent == "exclusions":
            # Look for exclusion information but present it clearly
            exclusion_keywords = ["exclude", "not cover", "exception", "limit", "restrict", "not eligible"]
            
            if any(keyword in section_lower for keyword in exclusion_keywords):
                return QueryService._create_clean_excerpt(section_text, 200)
        
        elif intent == "network_hospitals":
            # Look for hospital network information
            network_keywords = ["network", "hospital", "empanel", "tie-up", "cashless", "partner", "affiliated"]
            
            if any(keyword in section_lower for keyword in network_keywords):
                return QueryService._create_clean_excerpt(section_text, 200)
        
        elif intent == "premium_payment":
            # Enhanced premium and payment information extraction
            premium_keywords = [
                "premium", "payment", "pay", "cost", "price", "due", "installment", 
                "renewal", "amount", "fee", "charge", "mode", "method", "schedule",
                "grace period", "due date", "billing", "invoice", "annual", "monthly"
            ]
            
            # Check for strong premium/payment relevance
            keyword_matches = sum(1 for keyword in premium_keywords if keyword in section_lower)
            
            if keyword_matches >= 2:  # High relevance for premium payment
                # Extract payment-specific information
                sentences = section_text.split('.')
                payment_sentences = []
                
                for sentence in sentences:
                    sentence_lower = sentence.lower().strip()
                    if any(pay_word in sentence_lower for pay_word in [
                        "premium", "payment", "pay", "due", "amount", "cost", "fee",
                        "installment", "mode", "method", "grace", "renewal", "billing"
                    ]) and len(sentence.strip()) > 15:
                        # Avoid medical treatment content
                        if not any(medical_word in sentence_lower for medical_word in [
                            "treatment", "therapy", "medical", "hospital", "doctor", 
                            "surgery", "diagnosis", "disease", "illness", "injury"
                        ]):
                            payment_sentences.append(sentence.strip())
                
                if payment_sentences:
                    return '. '.join(payment_sentences[:3]) + '.'
                else:
                    return QueryService._create_clean_excerpt(section_text, 200)
            elif any(keyword in section_lower for keyword in premium_keywords):
                return QueryService._create_clean_excerpt(section_text, 200)
        
        # Enhanced general matching - prioritize clear, actionable content
        query_words = set(query_lower.split())
        section_words = set(section_lower.split())
        overlap = len(query_words.intersection(section_words))
        
        if overlap >= 2:  # Meaningful overlap
            # For general queries, try to extract the most relevant and clear parts
            sentences = section_text.split('.')
            relevant_sentences = []
            
            for sentence in sentences:
                sentence_words = set(sentence.lower().split())
                sentence_overlap = len(query_words.intersection(sentence_words))
                
                # Prioritize sentences with good overlap and reasonable length
                if sentence_overlap >= 1 and 20 <= len(sentence.strip()) <= 300:
                    relevant_sentences.append(sentence.strip())
            
            if relevant_sentences:
                return '. '.join(relevant_sentences[:2]) + '.'
            else:
                return QueryService._create_clean_excerpt(section_text, 200)
        
        return ""
    
    @staticmethod
    def _create_clean_excerpt(text: str, max_length: int) -> str:
        """Create a clean, readable excerpt from text"""
        # Remove extra whitespace and normalize
        clean_text = ' '.join(text.split())
        
        if len(clean_text) <= max_length:
            return clean_text
        
        # Try to break at sentence boundary
        excerpt = clean_text[:max_length]
        last_period = excerpt.rfind('.')
        last_comma = excerpt.rfind(',')
        
        if last_period > max_length * 0.7:  # If sentence break is reasonably close
            return excerpt[:last_period + 1]
        elif last_comma > max_length * 0.8:  # If comma break is close
            return excerpt[:last_comma] + "..."
        else:
            return excerpt + "..."
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    @staticmethod
    def process_query(user_id: str, query: str, sections: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
        """Main query processing method with enhanced LLM capabilities"""
        try:
            # Use the enhanced processing method
            return QueryService.process_query_enhanced(user_id, query, sections, doc_name)
        except Exception as e:
            logger.error(f"Query processing error: {e}")
            return {
                "user_id": user_id,
                "query": query,
                "extracted_entities": {},
                "query_intent": [],
                "decision": "error",
                "amount": 0,
                "confidence": 0.0,
                "justifications": [f"Error processing query: {str(e)}"],
                "reasoning_steps": ["Error occurred during processing"],
                "references": [],
                "doc_name": doc_name,
                "timestamp": QueryService._get_timestamp(),
                "processing_summary": {
                    "entities_found": 0,
                    "relevant_sections": 0,
                    "decision_confidence": 0.0,
                    "analysis_type": "error"
                }
            }