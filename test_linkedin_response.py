#!/usr/bin/env python3
"""
Test what LinkedIn actually returns when we request a profile
"""

import requests
import sys
from linkedin_scraper.utils.scraping_utils import ScrapingUtils

def test_linkedin_response(url):
    """Test what LinkedIn returns for a given URL."""
    print(f"🔍 Testing LinkedIn response for: {url}")
    print("-" * 60)
    
    try:
        # Get a realistic user agent
        headers = {
            'User-Agent': ScrapingUtils.get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        print(f"📡 Making request with User-Agent: {headers['User-Agent'][:50]}...")
        
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        
        print(f"📊 Response Status: {response.status_code}")
        print(f"🔗 Final URL: {response.url}")
        print(f"📏 Content Length: {len(response.text)} characters")
        
        # Check for common LinkedIn blocking patterns
        content_lower = response.text.lower()
        
        blocking_indicators = {
            'authwall': 'authwall' in content_lower,
            'challenge': 'challenge' in content_lower,
            'captcha': 'captcha' in content_lower,
            'sign in': 'sign in' in content_lower,
            'login': 'login' in content_lower,
            'blocked': 'blocked' in content_lower,
            'unavailable': 'unavailable' in content_lower
        }
        
        print("\n🚫 Blocking indicators found:")
        for indicator, found in blocking_indicators.items():
            status = "❌ FOUND" if found else "✅ Clear"
            print(f"   {indicator}: {status}")
        
        # Look for profile indicators
        profile_indicators = {
            'profile name': '<h1' in content_lower,
            'headline': 'headline' in content_lower,
            'experience': 'experience' in content_lower,
            'education': 'education' in content_lower,
            'linkedin profile': 'linkedin.com/in/' in content_lower
        }
        
        print("\n👤 Profile content indicators:")
        for indicator, found in profile_indicators.items():
            status = "✅ Found" if found else "❌ Missing"
            print(f"   {indicator}: {status}")
        
        # Show first 500 characters of content
        print(f"\n📄 First 500 characters of response:")
        print("-" * 40)
        print(response.text[:500])
        print("-" * 40)
        
        # Check if this looks like a profile page or blocking page
        if any(blocking_indicators.values()):
            print("\n🛑 RESULT: LinkedIn is blocking/redirecting this request")
            return False
        elif any(profile_indicators.values()):
            print("\n✅ RESULT: This looks like a profile page")
            return True
        else:
            print("\n❓ RESULT: Unclear - might be a 404 or other page")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def main():
    """Test different LinkedIn URLs."""
    print("🔍 LinkedIn Response Test")
    print("=" * 50)
    
    test_urls = [
        "https://www.linkedin.com/in/test-direct",  # The URL we tried
        "hhttps://www.linkedin.com/in/jonathan-crawford/",  # Your original URL
        "https://www.linkedin.com/in/williamhgates",  # A real public profile
    ]
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n{'='*60}")
        print(f"TEST {i}: {url}")
        print('='*60)
        
        result = test_linkedin_response(url)
        
        if result:
            print("\n🎯 This URL might work for scraping")
        else:
            print("\n⚠️  This URL is blocked or invalid")
        
        if i < len(test_urls):
            input("\nPress Enter for next test...")

if __name__ == "__main__":
    main()
