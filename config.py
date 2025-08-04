"""Configuration settings for LinkedIn scraper."""

import os
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
PROXYCURL_API_KEY = os.getenv("PROXYCURL_API_KEY")  # For backwards compatibility
SCRAPING_API_KEY = os.getenv("SCRAPING_API_KEY")

# Mock data configuration
MOCK_DATA_URL = "https://gist.githubusercontent.com/example/mock-linkedin-profile.json"
MOCK_DATA_FILE = "data/mock/sample_profile.json"

# LinkedIn URLs and patterns
LINKEDIN_BASE_URL = "https://www.linkedin.com"
LINKEDIN_PROFILE_PATTERN = r"https://www\.linkedin\.com/in/[\w\-]+"

# Scraping configuration
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
]

# Rate limiting
DEFAULT_DELAY = 3
RANDOMIZE_DELAY = 0.5 * DEFAULT_DELAY
CONCURRENT_REQUESTS = 1
DOWNLOAD_TIMEOUT = 60

# Proxy configuration
PROXY_LIST = os.getenv("PROXY_LIST", "").split(",") if os.getenv("PROXY_LIST") else []

# Output configuration
OUTPUT_FORMATS = ["json", "csv", "xlsx"]
DEFAULT_OUTPUT_FORMAT = "json"

# Fields to extract from LinkedIn profiles
PROFILE_FIELDS = {
    "basic_info": [
        "name",
        "headline", 
        "location",
        "summary",
        "profile_picture_url",
        "connections_count",
        "follower_count"
    ],
    "experience": [
        "company_name",
        "job_title",
        "employment_type",
        "start_date",
        "end_date",
        "description",
        "location"
    ],
    "education": [
        "school_name",
        "degree",
        "field_of_study",
        "start_date",
        "end_date",
        "description"
    ],
    "skills": [
        "skill_name",
        "endorsement_count"
    ],
    "certifications": [
        "name",
        "issuing_organization",
        "issue_date",
        "expiration_date",
        "credential_id"
    ]
}

# Data cleaning configuration
FIELDS_TO_REMOVE = [
    "internal_id",
    "tracking_info", 
    "ads_data",
    "cookie_data"
]

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = "data/output/linkedin_scraper.log"

# Cache configuration
CACHE_ENABLED = True
CACHE_EXPIRY_SECONDS = 3600  # 1 hour
