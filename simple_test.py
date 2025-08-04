#!/usr/bin/env python3
"""
Simple test without subprocess to isolate the issue
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_direct_import():
    """Test importing the spider directly."""
    print("🧪 Testing Direct Spider Import")
    print("=" * 40)
    
    try:
        from linkedin_scraper.spiders.linkedin_profile import LinkedinProfileSpider
        print("✅ Spider imported successfully")
        
        # Create spider instance
        spider = LinkedinProfileSpider()
        print(f"✅ Spider instance created: {spider.name}")
        
        # Test spider methods
        urls = ["https://www.linkedin.com/in/test"]
        requests = list(spider.start_requests())
        print(f"✅ Generated {len(requests)} start requests")
        
        return True
        
    except Exception as e:
        print(f"❌ Spider import/creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_mock_only():
    """Test the mock functionality only."""
    print("\n🧪 Testing Mock-Only Functionality")
    print("=" * 40)
    
    try:
        from linkedin_extractor import LinkedInProfileExtractor
        
        extractor = LinkedInProfileExtractor()
        
        # Test mock extraction (should work without Scrapy)
        result = extractor._load_mock_data("https://www.linkedin.com/in/test")
        
        print(f"✅ Mock data loaded")
        print(f"   Name: {result.get('name')}")
        print(f"   Profile URL: {result.get('profile_url')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Mock test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_config_import():
    """Test config import from different contexts."""
    print("\n🧪 Testing Config Import")
    print("=" * 40)
    
    try:
        import config
        print(f"✅ Config imported from main context")
        print(f"   DEFAULT_DELAY: {config.DEFAULT_DELAY}")
        
        # Now test from inside linkedin_scraper
        from linkedin_scraper import settings
        print(f"✅ Settings imported")
        print(f"   DOWNLOAD_DELAY: {settings.DOWNLOAD_DELAY}")
        
        return True
        
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run simplified tests."""
    print("🔧 LinkedIn Scraper - Simplified Debug Tests")
    print("=" * 50)
    
    tests = [
        ("Config Import", test_config_import),
        ("Mock-Only Functionality", test_mock_only),
        ("Direct Spider Import", test_direct_import)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}")
        print("-" * len(test_name))
        result = test_func()
        results.append((test_name, result))
    
    print(f"\n📊 Results Summary:")
    passed = sum(1 for _, result in results if result)
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    print(f"\n🎯 {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All simplified tests passed! The issue is likely in the subprocess call.")
    else:
        print("🔧 Found issues in basic functionality - let's fix these first.")

if __name__ == "__main__":
    main()
