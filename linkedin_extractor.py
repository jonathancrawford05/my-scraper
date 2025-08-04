"""Module for extracting LinkedIn profile data using Scrapy."""

import time
import json
import logging
import subprocess
import tempfile
import os
from typing import Dict, Optional, Any, List
from pathlib import Path
from datetime import datetime

import config
from linkedin_scraper.utils.data_utils import FileHandler, DataValidator, DataCleaner
from linkedin_scraper.utils.scraping_utils import LinkedInUtils, ScrapingUtils

logger = logging.getLogger(__name__)


class LinkedInProfileExtractor:
    """Main class for extracting LinkedIn profile data."""
    
    def __init__(self):
        self.setup_logging()
        # Initialize logger for this instance
        self.logger = logging.getLogger(__name__)
    
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, config.LOG_LEVEL),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(config.LOG_FILE),
                logging.StreamHandler()
            ]
        )
    
    def extract_linkedin_profile(
        self,
        linkedin_profile_url: str,
        api_key: Optional[str] = None,
        mock: bool = False,
        output_format: str = "json"
    ) -> Dict[str, Any]:
        """Extract LinkedIn profile data using Scrapy or loads a premade JSON file.
        
        Args:
            linkedin_profile_url: The LinkedIn profile URL to extract data from.
            api_key: API key (not used in Scrapy implementation, kept for compatibility).
            mock: If True, loads mock data from a premade JSON file instead of scraping.
            output_format: Output format (json, csv, etc.).
        
        Returns:
            Dictionary containing the LinkedIn profile data.
        
        Raises:
            ValueError: If the URL is invalid or required parameters are missing.
            RuntimeError: If scraping fails.
        """
        logger.info(f"Starting profile extraction for: {linkedin_profile_url}")
        
        # Validate inputs
        if not linkedin_profile_url:
            raise ValueError("LinkedIn profile URL is required")
        
        if not mock and not ScrapingUtils.is_linkedin_url(linkedin_profile_url):
            raise ValueError(f"Invalid LinkedIn URL: {linkedin_profile_url}")
        
        # Handle mock data
        if mock:
            return self._load_mock_data(linkedin_profile_url)
        
        # Extract using Scrapy
        try:
            profile_data = self._extract_with_scrapy(linkedin_profile_url)
            
            # Validate extracted data
            issues = DataValidator.validate_profile_data(profile_data)
            if issues:
                logger.warning(f"Data validation issues: {issues}")
            
            # Clean the data
            cleaned_data = self._clean_profile_data(profile_data)
            
            logger.info(f"Successfully extracted profile: {cleaned_data.get('name', 'Unknown')}")
            return cleaned_data
            
        except Exception as e:
            logger.error(f"Failed to extract profile {linkedin_profile_url}: {e}")
            raise RuntimeError(f"Profile extraction failed: {e}")
    
    def _load_mock_data(self, linkedin_profile_url: str) -> Dict[str, Any]:
        """Load mock profile data."""
        logger.info("Loading mock profile data")
        
        # Try to load from local file first
        mock_data = FileHandler.load_mock_data("sample_profile.json")
        
        if mock_data:
            # Update the profile URL to match the requested one
            mock_data['profile_url'] = linkedin_profile_url
            return mock_data
        
        # Fallback to creating basic mock data
        return self._create_basic_mock_data(linkedin_profile_url)
    
    def _create_basic_mock_data(self, linkedin_profile_url: str) -> Dict[str, Any]:
        """Create basic mock data when no mock file is available."""
        profile_id = ScrapingUtils.extract_profile_id(linkedin_profile_url)
        
        return {
            "name": f"Mock User {profile_id or 'Unknown'}",
            "headline": "Mock Professional Title at Mock Company",
            "location": "Mock City, Mock State",
            "summary": "This is mock profile data for testing purposes.",
            "profile_picture_url": None,
            "profile_url": linkedin_profile_url,
            "connections_count": 500,
            "follower_count": 100,
            "experience": [
                {
                    "company_name": "Mock Company",
                    "job_title": "Mock Position",
                    "employment_type": "Full-time",
                    "start_date": "2020-01-01",
                    "end_date": None,
                    "description": "Mock job description",
                    "location": "Mock Location",
                    "duration": "3+ years"
                }
            ],
            "education": [
                {
                    "school_name": "Mock University",
                    "degree": "Bachelor's Degree",
                    "field_of_study": "Mock Field",
                    "start_date": "2016-09-01",
                    "end_date": "2020-05-31",
                    "description": "Mock education description",
                    "grade": None
                }
            ],
            "skills": [
                {"skill_name": "Mock Skill 1", "endorsement_count": 10},
                {"skill_name": "Mock Skill 2", "endorsement_count": 8}
            ],
            "certifications": [],
            "email": None,
            "phone": None,
            "scraped_at": datetime.now().isoformat(),
            "scraper_version": "1.0.0"
        }
    
    def _extract_with_scrapy(self, linkedin_profile_url: str) -> Dict[str, Any]:
        """Extract profile data using Scrapy spider."""
        logger.info(f"Extracting profile with Scrapy: {linkedin_profile_url}")
        
        # Create temporary output file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
            temp_output = temp_file.name
        
        try:
            # Build Scrapy command
            scrapy_cmd = [
                'scrapy', 'crawl', 'linkedin_profile',
                '-a', f'urls={linkedin_profile_url}',
                '-o', temp_output,
                '-s', f'LOG_LEVEL={config.LOG_LEVEL}',
                '--nolog'  # Suppress Scrapy's own logging to avoid confusion
            ]
            
            # Set working directory to the project root
            project_root = Path(__file__).parent.parent
            
            # Run Scrapy spider
            logger.debug(f"Running command: {' '.join(scrapy_cmd)}")
            result = subprocess.run(
                scrapy_cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode != 0:
                logger.error(f"Scrapy command failed: {result.stderr}")
                raise RuntimeError(f"Scrapy execution failed: {result.stderr}")
            
            # Read the scraped data
            if os.path.exists(temp_output) and os.path.getsize(temp_output) > 0:
                with open(temp_output, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    
                    # Handle JSONL format (one JSON object per line)
                    if content:
                        lines = content.split('\n')
                        for line in lines:
                            if line.strip():
                                try:
                                    return json.loads(line)
                                except json.JSONDecodeError:
                                    continue
                        
                        # If no valid JSON found, try parsing as single JSON
                        try:
                            return json.loads(content)
                        except json.JSONDecodeError as e:
                            logger.error(f"Failed to parse JSON output: {e}")
                            raise RuntimeError(f"Invalid JSON output from Scrapy: {e}")
            
            # If we get here, no data was extracted
            logger.warning("No data extracted by Scrapy")
            raise RuntimeError("No profile data extracted")
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_output):
                os.unlink(temp_output)
    
    def _clean_profile_data(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize profile data."""
        logger.debug("Cleaning profile data")
        
        cleaned = profile_data.copy()
        
        # Clean text fields
        text_fields = ['name', 'headline', 'location', 'summary']
        for field in text_fields:
            if cleaned.get(field):
                cleaned[field] = DataCleaner.clean_text(cleaned[field])
        
        # Clean name specifically
        if cleaned.get('name'):
            cleaned['name'] = DataCleaner.normalize_name(cleaned['name'])
        
        # Clean experience data
        if cleaned.get('experience'):
            cleaned_experience = []
            for exp in cleaned['experience']:
                if exp.get('company_name'):
                    exp['company_name'] = DataCleaner.clean_company_name(exp['company_name'])
                cleaned_experience.append(exp)
            cleaned['experience'] = cleaned_experience
        
        # Remove empty values and unwanted fields
        cleaned = self._remove_empty_and_unwanted_fields(cleaned)
        
        return cleaned
    
    def _remove_empty_and_unwanted_fields(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove empty values and unwanted fields from data."""
        cleaned = {}
        
        for key, value in data.items():
            # Skip fields specified in config
            if key in config.FIELDS_TO_REMOVE:
                continue
            
            # Skip empty values
            if value in [None, "", [], {}]:
                continue
            
            # Recursively clean nested dictionaries
            if isinstance(value, dict):
                cleaned_nested = self._remove_empty_and_unwanted_fields(value)
                if cleaned_nested:  # Only add if not empty after cleaning
                    cleaned[key] = cleaned_nested
            
            # Clean lists of dictionaries
            elif isinstance(value, list):
                if value:  # Only process non-empty lists
                    cleaned_list = []
                    for item in value:
                        if isinstance(item, dict):
                            cleaned_item = self._remove_empty_and_unwanted_fields(item)
                            if cleaned_item:
                                cleaned_list.append(cleaned_item)
                        elif item not in [None, "", [], {}]:
                            cleaned_list.append(item)
                    
                    if cleaned_list:
                        cleaned[key] = cleaned_list
            
            # Add non-empty values
            else:
                cleaned[key] = value
        
        return cleaned
    
    def extract_multiple_profiles(
        self,
        profile_urls: List[str],
        mock: bool = False,
        max_concurrent: int = 1
    ) -> List[Dict[str, Any]]:
        """Extract multiple LinkedIn profiles.
        
        Args:
            profile_urls: List of LinkedIn profile URLs to extract.
            mock: If True, loads mock data instead of scraping.
            max_concurrent: Maximum number of concurrent extractions (not implemented yet).
        
        Returns:
            List of profile data dictionaries.
        """
        logger.info(f"Extracting {len(profile_urls)} profiles")
        
        results = []
        for i, url in enumerate(profile_urls):
            try:
                logger.info(f"Processing profile {i+1}/{len(profile_urls)}: {url}")
                
                profile_data = self.extract_linkedin_profile(url, mock=mock)
                results.append(profile_data)
                
                # Add delay between requests to be respectful
                if not mock and i < len(profile_urls) - 1:
                    delay = ScrapingUtils.get_random_delay(
                        config.DEFAULT_DELAY,
                        config.DEFAULT_DELAY * 2
                    )
                    logger.debug(f"Waiting {delay:.2f} seconds before next request")
                    time.sleep(delay)
                    
            except Exception as e:
                logger.error(f"Failed to extract profile {url}: {e}")
                # Continue with other profiles even if one fails
                continue
        
        logger.info(f"Successfully extracted {len(results)} out of {len(profile_urls)} profiles")
        return results


# Backward compatibility function that matches the original API
def extract_linkedin_profile(
    linkedin_profile_url: str, 
    api_key: Optional[str] = None, 
    mock: bool = False
) -> Dict[str, Any]:
    """Extract LinkedIn profile data using Scrapy or loads a premade JSON file.
    
    This function provides backward compatibility with the original ProxyCurl API.
    
    Args:
        linkedin_profile_url: The LinkedIn profile URL to extract data from.
        api_key: API key (not used in this implementation, kept for compatibility).
        mock: If True, loads mock data from a premade JSON file instead of scraping.
    
    Returns:
        Dictionary containing the LinkedIn profile data.
    """
    extractor = LinkedInProfileExtractor()
    return extractor.extract_linkedin_profile(
        linkedin_profile_url=linkedin_profile_url,
        api_key=api_key,
        mock=mock
    )


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python linkedin_extractor.py <profile_url> [--mock]")
        sys.exit(1)
    
    url = sys.argv[1]
    use_mock = "--mock" in sys.argv
    
    try:
        result = extract_linkedin_profile(url, mock=use_mock)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
