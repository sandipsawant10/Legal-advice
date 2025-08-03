"""
Constants and keywords for insurance document processing
"""

INSURANCE_TERMS = {
    "coverage": ["cover", "coverage", "covered", "insure", "insurance", "protect", "protection"],
    "claims": ["claim", "process", "procedure", "file", "submit", "reimburse", "reimbursement"],
    "benefits": ["benefit", "payout", "compensation", "amount", "sum"],
    "exclusions": ["exclude", "exclusion", "not covered", "exception", "exempt"],
    "medical": ["hospital", "treatment", "medical", "surgery", "doctor", "emergency"],
    "accident": ["accident", "injury", "damage", "crash", "collision"],
    "premium": ["premium", "payment", "cost", "price", "fee", "charge"],
    "vehicle": ["vehicle", "car", "bike", "automobile", "two-wheeler", "four-wheeler"]
}

CLAIM_PROCESS_KEYWORDS = {
    "cashless": ["cashless", "network hospital", "pre-authorization", "pre-auth", "direct billing"],
    "reimbursement": ["reimbursement", "reimburse", "pay and claim", "submit claim"],
    "documentation": ["documents", "bills", "receipts", "forms", "papers"],
    "timeline": ["deadline", "within", "hours", "days", "time limit"]
}

# Coverage decision keywords
COVERAGE_KEYWORDS = [
    'covered', 'eligible', 'included', 'payable', 'reimbursable',
    'benefit', 'compensation', 'allowable', 'approved'
]

EXCLUSION_KEYWORDS = [
    'excluded', 'not covered', 'not eligible', 'not payable',
    'excluded from', 'limitation', 'restriction', 'waiting period'
]

# Medical terms for entity extraction
MEDICAL_TERMS = [
    'surgery', 'operation', 'procedure', 'treatment', 'therapy',
    'knee', 'hip', 'heart', 'brain', 'spine', 'shoulder', 'ankle',
    'cancer', 'diabetes', 'hypertension', 'accident', 'injury'
]

# Indian cities for location extraction
INDIAN_CITIES = [
    'mumbai', 'delhi', 'bangalore', 'hyderabad', 'chennai', 'kolkata',
    'pune', 'ahmedabad', 'jaipur', 'lucknow', 'kanpur', 'nagpur',
    'indore', 'thane', 'bhopal', 'visakhapatnam', 'pimpri', 'patna'
]

# Policy terms
POLICY_TERMS = ['covered', 'excluded', 'eligible', 'benefit', 'claim', 'reimbursement']

# Amount extraction patterns
AMOUNT_PATTERNS = [
    r'(?:rs\.?|rupees?|inr)\s*(\d+(?:,\d+)*(?:\.\d+)?)',
    r'(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:rs\.?|rupees?|inr)',
    r'sum\s+insured.*?(\d+(?:,\d+)*)',
    r'coverage.*?(\d+(?:,\d+)*)',
    r'limit.*?(\d+(?:,\d+)*)'
]

# Age extraction patterns
AGE_PATTERNS = [
    r'(\d+)[-\s]*(?:year|yr|y)[-\s]*old',
    r'(\d+)[-\s]*(?:years|yrs)',
    r'age\s*(\d+)',
    r'(\d+)m\b',  # 46M format
    r'(\d+)f\b'   # 46F format
]

# Duration extraction patterns
DURATION_PATTERNS = [
    r'(\d+)[-\s]*(?:month|months|mon)[-\s]*(?:old|policy)',
    r'(\d+)[-\s]*(?:year|years|yr)[-\s]*(?:old|policy)',
    r'policy.*?(\d+)[-\s]*(?:month|months)',
    r'(\d+)[-\s]*month.*?policy'
]