"""Tests for LinkedIn profile extractor."""

import unittest
import json
from linkedin_extractor import extract_linkedin_profile, LinkedInProfileExtractor


class TestLinkedInProfileExtractor(unittest.TestCase):
    """Test cases for LinkedIn profile extractor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.extractor = LinkedInProfileExtractor()
        self.test_url = "https://www.linkedin.com/in/test-profile"
    
    def test_mock_extraction(self):
        """Test mock data extraction."""
        result = extract_linkedin_profile(self.test_url, mock=True)
        
        # Verify basic structure
        self.assertIsInstance(result, dict)
        self.assertIn('name', result)
        self.assertIn('profile_url', result)
        self.assertEqual(result['profile_url'], self.test_url)
        
        # Verify required fields
        required_fields = ['name', 'headline', 'location']
        for field in required_fields:
            self.assertIn(field, result)
    
    def test_invalid_url(self):
        """Test extraction with invalid URL."""
        invalid_url = "https://example.com/invalid"
        
        with self.assertRaises(ValueError):
            extract_linkedin_profile(invalid_url, mock=False)
    
    def test_empty_url(self):
        """Test extraction with empty URL."""
        with self.assertRaises(ValueError):
            extract_linkedin_profile("", mock=False)
    
    def test_multiple_profiles_mock(self):
        """Test multiple profile extraction with mock data."""
        urls = [
            "https://www.linkedin.com/in/test1",
            "https://www.linkedin.com/in/test2"
        ]
        
        results = self.extractor.extract_multiple_profiles(urls, mock=True)
        
        self.assertEqual(len(results), 2)
        for result in results:
            self.assertIsInstance(result, dict)
            self.assertIn('name', result)
    
    def test_data_cleaning(self):
        """Test data cleaning functionality."""
        dirty_data = {
            'name': '  John  Smith  ',
            'headline': 'Software Engineer\n\n',
            'location': '',
            'experience': [
                {
                    'company_name': '  Tech Corp Inc.  ',
                    'job_title': 'Engineer',
                    'description': None
                }
            ]
        }
        
        cleaned = self.extractor._remove_empty_and_unwanted_fields(dirty_data)
        
        # Empty location should be removed
        self.assertNotIn('location', cleaned)
        
        # Experience with None description should have description removed
        self.assertNotIn('description', cleaned['experience'][0])


class TestDataUtilities(unittest.TestCase):
    """Test data utility functions."""
    
    def test_linkedin_url_validation(self):
        """Test LinkedIn URL validation."""
        from linkedin_scraper.utils.scraping_utils import ScrapingUtils
        
        valid_urls = [
            "https://www.linkedin.com/in/test-profile",
            "https://linkedin.com/in/another-test"
        ]
        
        invalid_urls = [
            "https://example.com/profile",
            "https://facebook.com/profile",
            ""
        ]
        
        for url in valid_urls:
            self.assertTrue(ScrapingUtils.is_linkedin_url(url))
        
        for url in invalid_urls:
            self.assertFalse(ScrapingUtils.is_linkedin_url(url))
    
    def test_data_validation(self):
        """Test data validation."""
        from linkedin_scraper.utils.data_utils import DataValidator
        
        valid_profile = {
            'name': 'John Smith',
            'profile_url': 'https://www.linkedin.com/in/johnsmith',
            'email': 'john@example.com'
        }
        
        invalid_profile = {
            'name': '',
            'profile_url': 'invalid-url',
            'email': 'invalid-email'
        }
        
        valid_issues = DataValidator.validate_profile_data(valid_profile)
        invalid_issues = DataValidator.validate_profile_data(invalid_profile)
        
        self.assertEqual(len(valid_issues), 0)
        self.assertGreater(len(invalid_issues), 0)


if __name__ == '__main__':
    # Run specific test
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'mock':
        # Quick mock test
        result = extract_linkedin_profile(
            "https://www.linkedin.com/in/test-profile", 
            mock=True
        )
        print("Mock test result:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        # Run all tests
        unittest.main()
