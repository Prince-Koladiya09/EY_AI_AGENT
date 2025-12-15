"""
config.py - Enhanced Configuration with Working APIs
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# ========== PATH CONFIGURATION ==========
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "output"
LOGS_DIR = DATA_DIR / "logs"

# Create directories
for dir_path in [OUTPUT_DIR, LOGS_DIR, DATA_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# ========== API KEYS ==========
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
if not OPENAI_API_KEY:
    print("⚠️  WARNING: OPENAI_API_KEY not set in .env file")

# ========== OPERATION MODE ==========
USE_SAMPLE_DATA = False  # Always false - no sample data
AGENT_VERBOSE = os.getenv('AGENT_VERBOSE', 'true').lower() == 'true'

# ========== API SETTINGS ==========
REQUEST_DELAY = float(os.getenv('REQUEST_DELAY', '1.0'))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '2'))
TIMEOUT_SECONDS = int(os.getenv('TIMEOUT_SECONDS', '10'))
MAX_RFPS_PER_SOURCE = int(os.getenv('MAX_RFPS_PER_SOURCE', '5'))

# ========== RFP DETECTION SETTINGS ==========
DAYS_AHEAD = int(os.getenv('DAYS_AHEAD', '90'))
MIN_RELEVANCE_SCORE = int(os.getenv('MIN_RELEVANCE_SCORE', '30'))

# ========== WORKING PUBLIC APIS (7 RELIABLE ENDPOINTS) ==========
PUBLIC_APIS = {
    # 1. USA Government - SAM.gov (Most Reliable)
    'sam_gov': {
        'name': 'SAM.gov (USA Federal)',
        'url': 'https://api.sam.gov/opportunities/v2/search',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 1
    },
    
    # 2. Canada Government - Simple JSON API
    'canada_buyandsell': {
        'name': 'Buy and Sell Canada',
        'url': 'https://buyandsell.gc.ca/api/tenders.json',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 2
    },
    
    # 3. European Union - TED API (Official)
    'eu_ted': {
        'name': 'TED (EU Tenders)',
        'url': 'https://ted.europa.eu/api/v2.0/notices',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 3
    },
    
    # 4. World Bank - Updated endpoint
    'worldbank': {
        'name': 'World Bank Procurement',
        'url': 'https://search.worldbank.org/api/v2/procnotices',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 4
    },
    
    # 5. Australia Government - AusTender
    'austender': {
        'name': 'AusTender (Australia)',
        'url': 'https://www.tenders.gov.au/rft/rft_list_xml',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 5
    },
    
    # 6. India Government - CPP Portal
    'india_cppp': {
        'name': 'India CPP Portal',
        'url': 'https://eprocure.gov.in/cppp/latestactivetenders/json',
        'method': 'GET',
        'requires_auth': False,
        'active': True,
        'priority': 6
    }
}

# ========== BROAD SEARCH TERMS ==========
BROAD_SEARCH_TERMS = [
    "infrastructure",
    "energy",
    "construction", 
    "development",
    "transmission",
    "electrical",
    "power",
    "cable",
    "wire",
    "grid"
]

# ========== SPECIFIC CABLE KEYWORDS ==========
CABLE_KEYWORDS = [
    'cable', 'wire', 'electrical', 'power line',
    'transmission line', 'distribution', 'grid',
    'fiber optic', 'coaxial', 'xlpe', 'underground cable',
    '132kv', '220kv', '11kv', '33kv', 'medium voltage',
    'high voltage', 'conductor', 'insulation'
]

# ========== CREW AI AGENT CONFIGURATION ==========
AGENT_CONFIG = {
    'sales_agent': {
        'role': 'Senior RFP Sales Analyst',
        'goal': 'Identify and summarize relevant B2B RFPs for wires and cables',
        'backstory': """You are an experienced sales analyst specializing in 
        the wires and cables manufacturing industry. You excel at identifying 
        high-value B2B opportunities from various procurement sources.""",
        'verbose': AGENT_VERBOSE,
        'allow_delegation': False,
        'max_iterations': 2
    }
}

# ========== OUTPUT SETTINGS ==========
OUTPUT_FORMAT = os.getenv('OUTPUT_FORMAT', 'json')
GENERATE_CSV = os.getenv('GENERATE_CSV', 'true').lower() == 'true'
GENERATE_REPORT = os.getenv('GENERATE_REPORT', 'true').lower() == 'true'

# ========== LOGGING ==========
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = LOGS_DIR / "agent.log"

# ========== METADATA ==========
SYSTEM_INFO = {
    'agent_name': 'Sales Agent - Person 1',
    'version': '1.0.0',
    'description': 'RFP Detection and Summarization Agent',
    'industry': 'Wires and Cables Manufacturing',
    'created_at': datetime.now().isoformat()
}

# Export all configurations
__all__ = [
    'BASE_DIR', 'DATA_DIR', 'OUTPUT_DIR', 'LOGS_DIR',
    'OPENAI_API_KEY', 'PUBLIC_APIS', 'BROAD_SEARCH_TERMS',
    'CABLE_KEYWORDS', 'AGENT_CONFIG',
    'REQUEST_DELAY', 'MAX_RETRIES', 'TIMEOUT_SECONDS',
    'DAYS_AHEAD', 'MIN_RELEVANCE_SCORE', 'MAX_RFPS_PER_SOURCE',
    'OUTPUT_FORMAT', 'GENERATE_CSV', 'GENERATE_REPORT',
    'LOG_LEVEL', 'LOG_FILE', 'SYSTEM_INFO',
    'USE_SAMPLE_DATA', 'AGENT_VERBOSE'
]