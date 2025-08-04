"""Data processing utilities."""

import re
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pathlib import Path

logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean and normalize scraped data."""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Clean text by removing extra whitespace and special characters."""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove special characters that might cause issues
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        
        return text
    
    @staticmethod
    def normalize_name(name: str) -> str:
        """Normalize person names."""
        if not name:
            return ""
        
        # Clean the name
        name = DataCleaner.clean_text(name)
        
        # Title case for names
        return name.title()
    
    @staticmethod
    def clean_company_name(company: str) -> str:
        """Clean and normalize company names."""
        if not company:
            return ""
        
        company = DataCleaner.clean_text(company)
        
        # Remove common suffixes that might be inconsistent
        suffixes = [' Inc.', ' Inc', ' LLC', ' Ltd.', ' Ltd', ' Corp.', ' Corp']
        for suffix in suffixes:
            if company.endswith(suffix):
                company = company[:-len(suffix)].strip()
                break
        
        return company
    
    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """Extract email from text."""
        if not text:
            return None
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        
        return matches[0] if matches else None
    
    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """Extract phone number from text."""
        if not text:
            return None
        
        # Simple phone pattern - can be enhanced
        phone_pattern = r'(\+?1?[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
        match = re.search(phone_pattern, text)
        
        if match:
            return ''.join(match.groups())
        
        return None
    
    @staticmethod
    def parse_connections_count(text: str) -> Optional[int]:
        """Parse connections count from LinkedIn text."""
        if not text:
            return None
        
        # Handle formats like "500+ connections", "1,234 connections"
        text = text.lower()
        if 'connection' in text:
            # Extract numbers
            numbers = re.findall(r'[\d,]+', text)
            if numbers:
                # Remove commas and convert to int
                number_str = numbers[0].replace(',', '')
                try:
                    return int(number_str)
                except ValueError:
                    pass
        
        return None


class DateParser:
    """Parse various date formats from LinkedIn."""
    
    MONTH_NAMES = {
        'jan': 1, 'january': 1,
        'feb': 2, 'february': 2,
        'mar': 3, 'march': 3,
        'apr': 4, 'april': 4,
        'may': 5,
        'jun': 6, 'june': 6,
        'jul': 7, 'july': 7,
        'aug': 8, 'august': 8,
        'sep': 9, 'september': 9,
        'oct': 10, 'october': 10,
        'nov': 11, 'november': 11,
        'dec': 12, 'december': 12
    }
    
    @classmethod
    def parse_date(cls, date_str: str) -> Optional[Dict[str, int]]:
        """Parse date string into structured format."""
        if not date_str:
            return None
        
        date_str = date_str.lower().strip()
        
        # Handle "present"
        if date_str in ['present', 'current', 'now']:
            now = datetime.now()
            return {'year': now.year, 'month': now.month}
        
        # Try different patterns
        patterns = [
            r'(\w+)\s+(\d{4})',  # "January 2020"
            r'(\d{1,2})/(\d{4})',  # "01/2020"
            r'(\d{4})',  # "2020"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, date_str)
            if match:
                groups = match.groups()
                
                if len(groups) == 2:
                    if groups[0].isdigit():  # Month/Year format
                        month = int(groups[0])
                        year = int(groups[1])
                    else:  # Month name/Year format
                        month_name = groups[0][:3]  # First 3 letters
                        month = cls.MONTH_NAMES.get(month_name)
                        year = int(groups[1])
                        
                        if not month:
                            continue
                    
                    return {'year': year, 'month': month}
                
                elif len(groups) == 1:  # Year only
                    year = int(groups[0])
                    return {'year': year, 'month': None}
        
        return None
    
    @classmethod
    def parse_date_range(cls, range_str: str) -> tuple:
        """Parse date range string."""
        if not range_str:
            return None, None
        
        # Split on common separators
        separators = [' - ', ' to ', ' – ', ' — ']
        parts = None
        
        for sep in separators:
            if sep in range_str:
                parts = range_str.split(sep, 1)
                break
        
        if not parts:
            # Single date
            start_date = cls.parse_date(range_str)
            return start_date, None
        
        start_date = cls.parse_date(parts[0])
        end_date = cls.parse_date(parts[1]) if len(parts) > 1 else None
        
        return start_date, end_date


class DataValidator:
    """Validate scraped data."""
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format."""
        if not email:
            return False
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_linkedin_url(url: str) -> bool:
        """Validate LinkedIn profile URL."""
        if not url:
            return False
        
        pattern = r'https://www\.linkedin\.com/in/[\w\-]+'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def validate_profile_data(profile_data: Dict[str, Any]) -> List[str]:
        """Validate profile data and return list of issues."""
        issues = []
        
        # Required fields
        required_fields = ['name', 'profile_url']
        for field in required_fields:
            if not profile_data.get(field):
                issues.append(f"Missing required field: {field}")
        
        # Validate URL
        profile_url = profile_data.get('profile_url')
        if profile_url and not DataValidator.is_valid_linkedin_url(profile_url):
            issues.append(f"Invalid LinkedIn URL: {profile_url}")
        
        # Validate email if present
        email = profile_data.get('email')
        if email and not DataValidator.is_valid_email(email):
            issues.append(f"Invalid email format: {email}")
        
        return issues


class FileHandler:
    """Handle file operations for mock data and output."""
    
    @staticmethod
    def load_json_file(file_path: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """Load JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error(f"Error loading JSON file {file_path}: {e}")
            return None
    
    @staticmethod
    def save_json_file(data: Dict[str, Any], file_path: Union[str, Path]) -> bool:
        """Save data to JSON file."""
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Error saving JSON file {file_path}: {e}")
            return False
    
    @staticmethod
    def load_mock_data(mock_file: str) -> Optional[Dict[str, Any]]:
        """Load mock profile data."""
        mock_path = Path("data/mock") / mock_file
        
        if mock_path.exists():
            return FileHandler.load_json_file(mock_path)
        
        logger.warning(f"Mock file not found: {mock_path}")
        return None


class ProfileMatcher:
    """Match and compare profiles."""
    
    @staticmethod
    def calculate_similarity(profile1: Dict[str, Any], profile2: Dict[str, Any]) -> float:
        """Calculate similarity between two profiles."""
        # Simple similarity based on name and company
        score = 0.0
        
        # Name similarity
        name1 = profile1.get('name', '').lower()
        name2 = profile2.get('name', '').lower()
        if name1 and name2:
            if name1 == name2:
                score += 0.5
            elif name1 in name2 or name2 in name1:
                score += 0.3
        
        # Company similarity (from experience)
        companies1 = set()
        companies2 = set()
        
        for exp in profile1.get('experience', []):
            if exp.get('company_name'):
                companies1.add(exp['company_name'].lower())
        
        for exp in profile2.get('experience', []):
            if exp.get('company_name'):
                companies2.add(exp['company_name'].lower())
        
        if companies1 and companies2:
            common_companies = companies1.intersection(companies2)
            if common_companies:
                score += min(0.5, len(common_companies) * 0.1)
        
        return min(1.0, score)
    
    @staticmethod
    def is_duplicate(profile1: Dict[str, Any], profile2: Dict[str, Any], threshold: float = 0.8) -> bool:
        """Check if two profiles are likely duplicates."""
        similarity = ProfileMatcher.calculate_similarity(profile1, profile2)
        return similarity >= threshold
