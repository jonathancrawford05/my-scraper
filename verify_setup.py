#!/usr/bin/env python3
"""
Quick setup verification script for LinkedIn Scraper
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing imports...")
    
    try:
        import scrapy
        print("✅ Scrapy imported successfully")
    except ImportError as e:
        print(f"❌ Scrapy import failed: {e}")
        return False
    
    try:
        # Add the project root to Python path
        project_root = Path(__file__).parent
        sys.path.insert(0, str(project_root))
        
        import config
        print("✅ Config module imported")
        
        from linkedin_extractor import extract_linkedin_profile, LinkedInProfileExtractor
        print("✅ LinkedIn extractor imported")
        
        from linkedin_scraper.items import LinkedinProfileItem
        print("✅ Scrapy items imported")
        
        from linkedin_scraper.utils.data_utils import DataCleaner
        print("✅ Data utilities imported")
        
        from linkedin_scraper.utils.scraping_utils import ScrapingUtils
        print("✅ Scraping utilities imported")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_mock_extraction():
    """Test mock data extraction."""
    print("\n🧪 Testing mock extraction...")
    
    try:
        from linkedin_extractor import extract_linkedin_profile
        
        test_url = "https://www.linkedin.com/in/test-profile"
        result = extract_linkedin_profile(test_url, mock=True)
        
        # Verify result structure
        required_fields = ['name', 'profile_url', 'headline']
        for field in required_fields:
            if field not in result:
                print(f"❌ Missing field: {field}")
                return False
        
        print(f"✅ Mock extraction successful")
        print(f"   Name: {result.get('name')}")
        print(f"   Headline: {result.get('headline')}")
        print(f"   Experience entries: {len(result.get('experience', []))}")
        
        return True
        
    except Exception as e:
        print(f"❌ Mock extraction failed: {e}")
        return False

def test_data_utilities():
    """Test data utility functions."""
    print("\n🧪 Testing data utilities...")
    
    try:
        from linkedin_scraper.utils.scraping_utils import ScrapingUtils
        from linkedin_scraper.utils.data_utils import DataValidator
        
        # Test URL validation
        valid_url = "https://www.linkedin.com/in/test-profile"
        invalid_url = "https://example.com/profile"
        
        if not ScrapingUtils.is_linkedin_url(valid_url):
            print("❌ Valid URL not recognized")
            return False
        
        if ScrapingUtils.is_linkedin_url(invalid_url):
            print("❌ Invalid URL incorrectly validated")
            return False
        
        print("✅ URL validation working")
        
        # Test email validation
        if not DataValidator.is_valid_email("test@example.com"):
            print("❌ Valid email not recognized")
            return False
        
        if DataValidator.is_valid_email("invalid-email"):
            print("❌ Invalid email incorrectly validated")
            return False
        
        print("✅ Email validation working")
        
        return True
        
    except Exception as e:
        print(f"❌ Data utilities test failed: {e}")
        return False

def test_configuration():
    """Test configuration loading."""
    print("\n🧪 Testing configuration...")
    
    try:
        import config
        
        # Check if key configuration values exist
        required_configs = ['DEFAULT_DELAY', 'USER_AGENTS', 'PROFILE_FIELDS']
        for config_name in required_configs:
            if not hasattr(config, config_name):
                print(f"❌ Missing configuration: {config_name}")
                return False
        
        print("✅ Configuration loaded successfully")
        print(f"   Default delay: {config.DEFAULT_DELAY}s")
        print(f"   User agents: {len(config.USER_AGENTS)} configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def check_directories():
    """Check that required directories exist."""
    print("\n🧪 Checking directories...")
    
    required_dirs = [
        'data/mock',
        'data/output',
        'linkedin_scraper/spiders',
        'linkedin_scraper/utils',
        'tests'
    ]
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            print(f"❌ Missing directory: {dir_path}")
            return False
    
    print("✅ All required directories exist")
    return True

def check_files():
    """Check that key files exist."""
    print("\n🧪 Checking key files...")
    
    required_files = [
        'requirements.txt',
        'scrapy.cfg',
        'config.py',
        'linkedin_extractor.py',
        'data/mock/sample_profile.json',
        'linkedin_scraper/settings.py',
        'linkedin_scraper/spiders/linkedin_profile.py'
    ]
    
    for file_path in required_files:
        if not Path(file_path).exists():
            print(f"❌ Missing file: {file_path}")
            return False
    
    print("✅ All required files exist")
    return True

def main():
    """Run all verification tests."""
    print("🕷️ LinkedIn Scraper - Setup Verification")
    print("=" * 50)
    
    tests = [
        ("Directory Structure", check_directories),
        ("File Existence", check_files),
        ("Configuration", test_configuration),
        ("Module Imports", test_imports),
        ("Data Utilities", test_data_utilities),
        ("Mock Extraction", test_mock_extraction)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * (len(test_name) + 4))
        
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print(f"\n📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Setup is complete.")
        print("\n💡 Next steps:")
        print("   1. Run: python examples.py")
        print("   2. Try: python cli.py --url 'https://www.linkedin.com/in/test' --mock")
        print("   3. Read the README.md for detailed usage instructions")
        return True
    else:
        print("❌ Some tests failed. Please check the setup.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
