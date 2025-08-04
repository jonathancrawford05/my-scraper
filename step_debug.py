#!/usr/bin/env python3
"""
Step-by-step debugging to isolate the exact issue
"""

import os
import sys
import json
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def step1_test_basic_imports():
    """Step 1: Test basic imports"""
    print("🧪 STEP 1: Testing Basic Imports")
    print("-" * 40)
    
    try:
        # Test config import
        import config
        print("✅ config imported")
        
        # Test main extractor import  
        from linkedin_extractor import LinkedInProfileExtractor
        print("✅ LinkedInProfileExtractor imported")
        
        # Create instance
        extractor = LinkedInProfileExtractor()
        print("✅ LinkedInProfileExtractor instance created")
        
        return True
    except Exception as e:
        print(f"❌ Basic imports failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def step2_test_mock_functionality():
    """Step 2: Test mock functionality (no Scrapy needed)"""
    print("\n🧪 STEP 2: Testing Mock Functionality")
    print("-" * 40)
    
    try:
        from linkedin_extractor import extract_linkedin_profile
        
        # Test mock extraction
        result = extract_linkedin_profile(
            "https://www.linkedin.com/in/test-step2",
            mock=True
        )
        
        print("✅ Mock extraction successful")
        print(f"   Name: {result.get('name')}")
        print(f"   URL: {result.get('profile_url')}")
        
        return True
    except Exception as e:
        print(f"❌ Mock functionality failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def step3_test_scrapy_imports():
    """Step 3: Test Scrapy-related imports"""
    print("\n🧪 STEP 3: Testing Scrapy Imports")
    print("-" * 40)
    
    try:
        # Test scrapy import
        import scrapy
        print("✅ scrapy imported")
        
        # Test our spider import
        from linkedin_scraper.spiders.linkedin_profile import LinkedinProfileSpider
        print("✅ LinkedinProfileSpider imported")
        
        # Test creating spider instance
        spider = LinkedinProfileSpider()
        print(f"✅ Spider instance created: {spider.name}")
        
        return True
    except Exception as e:
        print(f"❌ Scrapy imports failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def step4_test_scrapy_command():
    """Step 4: Test scrapy command line"""
    print("\n🧪 STEP 4: Testing Scrapy Command")
    print("-" * 40)
    
    try:
        import subprocess
        
        # Test scrapy --version
        result = subprocess.run(['scrapy', '--version'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print(f"✅ scrapy command available: {result.stdout.strip()}")
        else:
            print(f"❌ scrapy command failed: {result.stderr}")
            return False
        
        # Test scrapy list
        project_dir = Path(__file__).parent
        result = subprocess.run(['scrapy', 'list'], 
                              capture_output=True, text=True, timeout=10,
                              cwd=project_dir)
        
        print(f"scrapy list return code: {result.returncode}")
        print(f"scrapy list stdout: {result.stdout}")
        print(f"scrapy list stderr: {result.stderr}")
        
        if result.returncode == 0:
            spiders = result.stdout.strip().split('\n')
            print(f"✅ Available spiders: {spiders}")
            
            if 'linkedin_profile' in spiders:
                print("✅ linkedin_profile spider found!")
                return True
            else:
                print("❌ linkedin_profile spider not found")
                return False
        else:
            print("❌ scrapy list command failed")
            return False
            
    except Exception as e:
        print(f"❌ Scrapy command test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run step-by-step debugging"""
    print("🔧 LinkedIn Scraper - Step-by-Step Debug")
    print("=" * 50)
    
    # Ensure we're in the right directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    print(f"Working directory: {project_dir}")
    
    steps = [
        ("Basic Imports", step1_test_basic_imports),
        ("Mock Functionality", step2_test_mock_functionality),
        ("Scrapy Imports", step3_test_scrapy_imports),
        ("Scrapy Command", step4_test_scrapy_command)
    ]
    
    for i, (step_name, step_func) in enumerate(steps, 1):
        print(f"\\n{'='*60}")
        result = step_func()
        
        if result:
            print(f"✅ STEP {i} PASSED: {step_name}")
        else:
            print(f"❌ STEP {i} FAILED: {step_name}")
            print("\n🛑 Stopping here - fix this step before continuing")
            break
        
        if i < len(steps):
            input("\nPress Enter to continue to next step...")
    
    print(f"\n🎯 Debug session complete!")

if __name__ == "__main__":
    main()
