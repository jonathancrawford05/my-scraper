#!/usr/bin/env python3
"""
Debug the Scrapy execution issue
"""

import subprocess
import os
import sys
from pathlib import Path

def test_scrapy_command():
    """Test the scrapy command directly to see what's failing."""
    print("🔍 Debugging Scrapy Execution")
    print("=" * 40)
    
    project_dir = Path(__file__).parent
    print(f"📁 Project directory: {project_dir}")
    print(f"📁 Current working directory: {os.getcwd()}")
    
    # Check if scrapy is available
    print("\n🐍 Checking Scrapy availability...")
    try:
        result = subprocess.run(['scrapy', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Scrapy available: {result.stdout.strip()}")
        else:
            print(f"❌ Scrapy version check failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ Scrapy command not found. Is it installed?")
        return False
    
    # Check scrapy.cfg
    scrapy_cfg = project_dir / "scrapy.cfg"
    print(f"\n📄 Checking scrapy.cfg: {'✅ Found' if scrapy_cfg.exists() else '❌ Missing'}")
    if scrapy_cfg.exists():
        with open(scrapy_cfg) as f:
            print("   Content:")
            for line in f:
                print(f"     {line.rstrip()}")
    
    # Check project structure
    print("\n📂 Project structure:")
    spider_dir = project_dir / "linkedin_scraper" / "spiders"
    spider_file = spider_dir / "linkedin_profile.py" 
    print(f"   linkedin_scraper/: {'✅' if (project_dir / 'linkedin_scraper').exists() else '❌'}")
    print(f"   linkedin_scraper/spiders/: {'✅' if spider_dir.exists() else '❌'}")
    print(f"   linkedin_profile.py: {'✅' if spider_file.exists() else '❌'}")
    
    # Test scrapy list command
    print("\n🕷️ Testing 'scrapy list' command...")
    os.chdir(project_dir)
    try:
        result = subprocess.run(['scrapy', 'list'], 
                              capture_output=True, text=True, 
                              cwd=project_dir)
        print(f"   Return code: {result.returncode}")
        print(f"   Stdout: {result.stdout}")
        print(f"   Stderr: {result.stderr}")
        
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
        print(f"❌ Exception running scrapy list: {e}")
        return False

def test_python_path():
    """Test if Python can import our modules."""
    print("\n🐍 Testing Python imports...")
    
    project_dir = Path(__file__).parent
    sys.path.insert(0, str(project_dir))
    
    try:
        import linkedin_scraper
        print("✅ linkedin_scraper package imported")
    except Exception as e:
        print(f"❌ Failed to import linkedin_scraper: {e}")
        return False
    
    try:
        from linkedin_scraper.spiders.linkedin_profile import LinkedinProfileSpider
        print("✅ LinkedinProfileSpider imported")
        return True
    except Exception as e:
        print(f"❌ Failed to import LinkedinProfileSpider: {e}")
        return False

def test_simplified_command():
    """Test a simplified scrapy command."""
    print("\n🧪 Testing simplified scrapy command...")
    
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    cmd = ['scrapy', 'crawl', 'linkedin_profile', '--help']
    print(f"   Command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_dir)
        print(f"   Return code: {result.returncode}")
        if result.stdout:
            print(f"   Stdout: {result.stdout[:500]}...")  # First 500 chars
        if result.stderr:
            print(f"   Stderr: {result.stderr[:500]}...")  # First 500 chars
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

def main():
    """Run all debug tests."""
    tests = [
        ("Scrapy Command", test_scrapy_command),
        ("Python Imports", test_python_path),
        ("Simplified Command", test_simplified_command)
    ]
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"🧪 {test_name}")
        print('='*50)
        
        try:
            result = test_func()
            if result:
                print(f"✅ {test_name} passed")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
