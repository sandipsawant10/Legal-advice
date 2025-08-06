"""
Constants and keywords for comprehensive insurance document processing
"""

# Comprehensive insurance terms categorization
INSURANCE_TERMS = {
    "coverage": ["cover", "coverage", "covered", "insure", "insurance", "protect", "protection", "scope", "extent", "included"],
    "claims": ["claim", "process", "procedure", "file", "submit", "reimburse", "reimbursement", "settlement", "processing"],
    "benefits": ["benefit", "payout", "compensation", "amount", "sum", "entitlement", "allowance", "payable"],
    "exclusions": ["exclude", "exclusion", "not covered", "exception", "exempt", "limitation", "restriction", "barred"],
    "medical": ["hospital", "treatment", "medical", "surgery", "doctor", "emergency", "healthcare", "clinical", "therapeutic"],
    "accident": ["accident", "injury", "damage", "crash", "collision", "incident", "mishap", "trauma"],
    "premium": ["premium", "payment", "cost", "price", "fee", "charge", "installment", "contribution", "dues"],
    "vehicle": ["vehicle", "car", "bike", "automobile", "two-wheeler", "four-wheeler", "motor", "automotive"],
    "policy": ["policy", "plan", "scheme", "contract", "agreement", "terms", "conditions", "provisions"],
    "renewal": ["renewal", "renew", "extend", "continuation", "refresh", "update"],
    "deductible": ["deductible", "excess", "co-pay", "self-retention", "franchise"],
    "network": ["network", "empaneled", "tie-up", "partner", "affiliated", "cashless"],
    "waiting_period": ["waiting", "period", "cool-off", "moratorium", "initial", "observation"],
    "documentation": ["documents", "papers", "certificates", "forms", "records", "evidence", "proof"]
}

# Comprehensive question pattern categories
QUESTION_PATTERNS = {
    "what_is": [
        "what is", "what are", "what does", "what means", "define", "definition of",
        "explain", "meaning of", "purpose of", "describe", "tell me about"
    ],
    "how_to": [
        "how to", "how do i", "how can i", "process to", "steps to", "procedure for",
        "way to", "method to", "approach to", "instructions for"
    ],
    "when_to": [
        "when to", "when should", "when can", "timing for", "deadline for",
        "time limit", "duration for", "period for"
    ],
    "where_to": [
        "where to", "where can", "which hospital", "location for", "place to",
        "address for", "contact for"
    ],
    "who_can": [
        "who can", "who is eligible", "who qualifies", "eligibility for",
        "criteria for", "requirements for"
    ],
    "why_is": [
        "why is", "why does", "reason for", "purpose of", "rationale for",
        "justification for", "basis for"
    ],
    "coverage_check": [
        "is covered", "am i covered", "does policy cover", "will insurance pay",
        "eligible for", "covered under", "includes", "encompasses"
    ],
    "amount_queries": [
        "how much", "amount", "cost", "price", "sum insured", "coverage limit",
        "maximum benefit", "payout", "compensation"
    ]
}

# Comprehensive informational topics
INFORMATIONAL_TOPICS = {
    "claim_process": [
        "claim process", "claim procedure", "filing claim", "claim settlement",
        "claim documentation", "claim timeline", "claim status", "claim approval"
    ],
    "policy_features": [
        "policy features", "benefits", "coverage details", "inclusions",
        "policy terms", "conditions", "provisions", "specifications"
    ],
    "eligibility": [
        "eligibility", "qualification", "criteria", "requirements",
        "age limit", "entry age", "maximum age", "minimum age"
    ],
    "waiting_periods": [
        "waiting period", "moratorium", "cooling period", "initial waiting",
        "pre-existing waiting", "specific waiting", "general waiting"
    ],
    "documentation": [
        "documents required", "paperwork", "forms needed", "certificates",
        "proofs", "evidences", "supporting documents", "medical records"
    ],
    "network_providers": [
        "network hospitals", "cashless facilities", "empaneled providers",
        "tie-up hospitals", "partner facilities", "affiliated centers"
    ],
    "exclusions": [
        "exclusions", "not covered", "limitations", "restrictions",
        "exceptions", "barred treatments", "uncovered conditions"
    ],
    "premium_related": [
        "premium", "payment", "installment", "dues", "contribution",
        "cost", "pricing", "charges", "fees"
    ],
    "renewal": [
        "renewal", "policy renewal", "continuation", "extension",
        "refresh", "update", "renew policy"
    ],
    "complaints": [
        "complaints", "grievance", "issues", "problems", "disputes",
        "resolution", "escalation", "customer service"
    ]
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

# Enhanced medical terms with comprehensive coverage
MEDICAL_TERMS = [
    # Body systems and parts
    'heart', 'cardiac', 'cardiovascular', 'coronary', 'artery', 'vein',
    'brain', 'neurological', 'nervous', 'cerebral', 'stroke', 'seizure',
    'lung', 'pulmonary', 'respiratory', 'breathing', 'asthma', 'pneumonia',
    'kidney', 'renal', 'dialysis', 'transplant', 'urinary', 'bladder',
    'liver', 'hepatic', 'hepatitis', 'cirrhosis', 'gallbladder',
    'stomach', 'gastric', 'intestinal', 'digestive', 'ulcer', 'hernia',
    'bone', 'orthopedic', 'fracture', 'joint', 'arthritis', 'osteoporosis',
    'skin', 'dermatology', 'burns', 'wounds', 'plastic surgery',
    'eye', 'ophthalmic', 'vision', 'cataract', 'glaucoma', 'retina',
    'ear', 'hearing', 'auditory', 'deafness', 'tinnitus',
    'thyroid', 'endocrine', 'diabetes', 'hormone', 'insulin',
    
    # Procedures and treatments
    'surgery', 'operation', 'procedure', 'treatment', 'therapy',
    'chemotherapy', 'radiotherapy', 'dialysis', 'bypass', 'angioplasty',
    'knee replacement', 'hip replacement', 'joint replacement',
    'appendectomy', 'tonsillectomy', 'gallbladder removal',
    'cesarean', 'delivery', 'maternity', 'pregnancy', 'childbirth',
    'dental', 'orthodontic', 'root canal', 'extraction',
    'physiotherapy', 'rehabilitation', 'occupational therapy',
    
    # Conditions and diseases
    'cancer', 'tumor', 'malignant', 'benign', 'oncology',
    'diabetes', 'hypertension', 'blood pressure', 'cholesterol',
    'infection', 'fever', 'inflammation', 'allergy', 'asthma',
    'mental health', 'depression', 'anxiety', 'psychiatric',
    'accident', 'injury', 'trauma', 'emergency', 'critical care',
    'chronic', 'acute', 'pre-existing', 'congenital', 'hereditary',
    
    # Specific body parts for common procedures
    'knee', 'hip', 'shoulder', 'ankle', 'wrist', 'elbow', 'spine',
    'neck', 'back', 'chest', 'abdomen', 'pelvis', 'head', 'face'
]

# Comprehensive list of Indian cities for location extraction
INDIAN_CITIES = [
    # Tier 1 cities
    'mumbai', 'delhi', 'bangalore', 'bengaluru', 'hyderabad', 'chennai', 'kolkata',
    'pune', 'ahmedabad', 'surat', 'jaipur', 'lucknow', 'kanpur', 'nagpur',
    
    # Tier 2 cities
    'indore', 'thane', 'bhopal', 'visakhapatnam', 'pimpri', 'patna',
    'vadodara', 'ghaziabad', 'ludhiana', 'agra', 'nashik', 'faridabad',
    'meerut', 'rajkot', 'kalyan', 'vasai-virar', 'varanasi', 'srinagar',
    'aurangabad', 'dhanbad', 'amritsar', 'navi mumbai', 'allahabad',
    'ranchi', 'howrah', 'coimbatore', 'jabalpur', 'gwalior', 'vijayawada',
    'jodhpur', 'madurai', 'raipur', 'kota', 'chandigarh', 'guwahati',
    
    # Additional cities
    'dehradun', 'shimla', 'mysore', 'tiruchirappalli', 'salem', 'mira-bhayandar',
    'thiruvananthapuram', 'bhiwandi', 'saharanpur', 'guntur', 'bikaner',
    'amravati', 'noida', 'jamshedpur', 'bhilai', 'warangal', 'cuttack',
    'firozabad', 'kochi', 'nellore', 'bhavnagar', 'siliguri', 'jamnagar'
]

# Enhanced policy terms for better matching
POLICY_TERMS = [
    'covered', 'excluded', 'eligible', 'benefit', 'claim', 'reimbursement',
    'deductible', 'co-pay', 'excess', 'limit', 'maximum', 'minimum',
    'waiting period', 'moratorium', 'grace period', 'premium', 'renewal',
    'lapse', 'forfeit', 'surrender', 'maturity', 'settlement',
    'nominee', 'beneficiary', 'policyholder', 'insured', 'proposer',
    'sum insured', 'coverage amount', 'policy term', 'tenure'
]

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