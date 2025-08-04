"""Define data processing pipelines."""

import json
import logging
import re
from datetime import datetime
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem
import config

logger = logging.getLogger(__name__)


class DataCleaningPipeline:
    """Clean and normalize scraped data."""
    
    def process_item(self, item, spider):
        """Clean item data."""
        adapter = ItemAdapter(item)
        
        # Remove fields specified in config
        for field in config.FIELDS_TO_REMOVE:
            if field in adapter:
                del adapter[field]
        
        # Clean text fields
        text_fields = ['name', 'headline', 'location', 'summary']
        for field in text_fields:
            if adapter.get(field):
                # Remove extra whitespace and normalize
                cleaned = re.sub(r'\s+', ' ', adapter[field]).strip()
                adapter[field] = cleaned
        
        # Normalize connections count
        if adapter.get('connections_count'):
            connections = adapter['connections_count']
            if isinstance(connections, str):
                # Extract numbers from strings like "500+ connections"
                numbers = re.findall(r'\d+', connections)
                if numbers:
                    adapter['connections_count'] = int(numbers[0])
                else:
                    adapter['connections_count'] = None
        
        # Add metadata
        adapter['scraped_at'] = datetime.now().isoformat()
        adapter['scraper_version'] = "1.0.0"
        
        return item


class DataValidationPipeline:
    """Validate scraped data quality."""
    
    def process_item(self, item, spider):
        """Validate item data."""
        adapter = ItemAdapter(item)
        
        # Check if required fields are present
        required_fields = ['name', 'profile_url']
        for field in required_fields:
            if not adapter.get(field):
                logger.warning(f"Missing required field '{field}' in item: {adapter.get('profile_url', 'unknown')}")
                raise DropItem(f"Missing required field: {field}")
        
        # Validate profile URL format
        profile_url = adapter.get('profile_url')
        if profile_url and not re.match(config.LINKEDIN_PROFILE_PATTERN, profile_url):
            logger.warning(f"Invalid LinkedIn profile URL format: {profile_url}")
            raise DropItem(f"Invalid LinkedIn profile URL: {profile_url}")
        
        # Validate email format if present
        email = adapter.get('email')
        if email:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                logger.warning(f"Invalid email format: {email}")
                adapter['email'] = None  # Remove invalid email instead of dropping item
        
        return item


class DuplicatesPipeline:
    """Filter out duplicate profiles."""
    
    def __init__(self):
        self.seen_urls = set()
    
    def process_item(self, item, spider):
        """Check for duplicate profiles."""
        adapter = ItemAdapter(item)
        profile_url = adapter.get('profile_url')
        
        if profile_url in self.seen_urls:
            logger.info(f"Duplicate profile found: {profile_url}")
            raise DropItem(f"Duplicate profile: {profile_url}")
        else:
            self.seen_urls.add(profile_url)
            return item


class JsonExportPipeline:
    """Export data to JSON files."""
    
    def __init__(self):
        self.files = {}
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def open_spider(self, spider):
        """Open files when spider starts."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"data/output/linkedin_profiles_{timestamp}.json"
        self.files[spider] = open(filename, 'w', encoding='utf-8')
        logger.info(f"Opened output file: {filename}")
    
    def close_spider(self, spider):
        """Close files when spider closes."""
        if spider in self.files:
            self.files[spider].close()
            del self.files[spider]
    
    def process_item(self, item, spider):
        """Write item to JSON file."""
        line = json.dumps(ItemAdapter(item).asdict(), ensure_ascii=False) + "\n"
        self.files[spider].write(line)
        return item


class DatabasePipeline:
    """Store data in database (placeholder for future implementation)."""
    
    def __init__(self):
        # Initialize database connection here
        pass
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def open_spider(self, spider):
        """Initialize database connection."""
        pass
    
    def close_spider(self, spider):
        """Close database connection."""
        pass
    
    def process_item(self, item, spider):
        """Store item in database."""
        # Implement database storage logic here
        logger.info(f"Storing item in database: {ItemAdapter(item).get('name')}")
        return item


class DataEnrichmentPipeline:
    """Enrich scraped data with additional information."""
    
    def process_item(self, item, spider):
        """Enrich item with additional data."""
        adapter = ItemAdapter(item)
        
        # Calculate total experience years
        experience = adapter.get('experience', [])
        if experience:
            total_experience = self._calculate_total_experience(experience)
            adapter['total_experience_years'] = total_experience
        
        # Extract company names from experience
        if experience:
            companies = [exp.get('company_name') for exp in experience if exp.get('company_name')]
            adapter['companies_worked'] = list(set(companies))  # Remove duplicates
        
        # Calculate education level
        education = adapter.get('education', [])
        if education:
            education_level = self._determine_education_level(education)
            adapter['education_level'] = education_level
        
        return item
    
    def _calculate_total_experience(self, experience):
        """Calculate total years of experience."""
        # This is a simplified calculation
        # In reality, you'd need to parse dates and handle overlapping positions
        return len(experience)  # Placeholder
    
    def _determine_education_level(self, education):
        """Determine highest education level."""
        degrees = [edu.get('degree', '').lower() for edu in education if edu.get('degree')]
        
        if any('phd' in degree or 'doctorate' in degree for degree in degrees):
            return 'PhD'
        elif any('master' in degree or 'mba' in degree for degree in degrees):
            return 'Masters'
        elif any('bachelor' in degree for degree in degrees):
            return 'Bachelors'
        elif any('associate' in degree for degree in degrees):
            return 'Associates'
        else:
            return 'Other'
