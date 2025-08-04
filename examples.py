"""Example usage scripts for LinkedIn Profile Scraper."""

import json
import time
from linkedin_extractor import LinkedInProfileExtractor, extract_linkedin_profile


def example_single_profile():
    """Example: Extract a single profile with mock data."""
    print("🧪 Example 1: Single Profile Extraction (Mock)")
    print("=" * 50)
    
    url = "https://www.linkedin.com/in/example-profile"
    
    try:
        # Extract with mock data for testing
        profile = extract_linkedin_profile(url, mock=True)
        
        print(f"✅ Successfully extracted profile:")
        print(f"   Name: {profile['name']}")
        print(f"   Headline: {profile['headline']}")
        print(f"   Location: {profile['location']}")
        print(f"   Experience: {len(profile.get('experience', []))} positions")
        print(f"   Education: {len(profile.get('education', []))} entries")
        print(f"   Skills: {len(profile.get('skills', []))} skills")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def example_multiple_profiles():
    """Example: Extract multiple profiles."""
    print("🧪 Example 2: Multiple Profile Extraction (Mock)")
    print("=" * 50)
    
    urls = [
        "https://www.linkedin.com/in/john-smith",
        "https://www.linkedin.com/in/jane-doe", 
        "https://www.linkedin.com/in/mike-wilson"
    ]
    
    extractor = LinkedInProfileExtractor()
    
    try:
        profiles = extractor.extract_multiple_profiles(urls, mock=True)
        
        print(f"✅ Successfully extracted {len(profiles)} profiles:")
        for i, profile in enumerate(profiles, 1):
            print(f"   {i}. {profile['name']} - {profile['headline']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def example_custom_processing():
    """Example: Custom data processing."""
    print("🧪 Example 3: Custom Data Processing")
    print("=" * 50)
    
    url = "https://www.linkedin.com/in/software-engineer"
    
    try:
        # Extract profile
        profile = extract_linkedin_profile(url, mock=True)
        
        # Custom processing
        processed_data = {
            'basic_info': {
                'name': profile.get('name'),
                'title': profile.get('headline'),
                'location': profile.get('location')
            },
            'career_summary': {
                'total_positions': len(profile.get('experience', [])),
                'current_company': None,
                'years_experience': 0
            },
            'education_summary': {
                'degrees': len(profile.get('education', [])),
                'highest_degree': None
            },
            'skills_count': len(profile.get('skills', []))
        }
        
        # Extract current company
        experience = profile.get('experience', [])
        if experience:
            current_job = experience[0]  # Assuming first is most recent
            processed_data['career_summary']['current_company'] = current_job.get('company_name')
        
        # Find highest degree
        education = profile.get('education', [])
        degree_hierarchy = ['PhD', 'Masters', 'Bachelors', 'Associates']
        for degree_level in degree_hierarchy:
            for edu in education:
                if degree_level.lower() in edu.get('degree', '').lower():
                    processed_data['education_summary']['highest_degree'] = degree_level
                    break
            if processed_data['education_summary']['highest_degree']:
                break
        
        print("✅ Custom processed data:")
        print(json.dumps(processed_data, indent=2))
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def example_real_scraping():
    """Example: Real scraping (commented out for safety)."""
    print("🧪 Example 4: Real Scraping (Educational)")
    print("=" * 50)
    
    print("⚠️ This example shows how to perform real scraping.")
    print("⚠️ Uncomment and modify responsibly, ensuring compliance with:")
    print("   - LinkedIn's Terms of Service")
    print("   - Applicable data privacy laws (GDPR, CCPA, etc.)")
    print("   - Ethical scraping practices")
    print()
    
    # UNCOMMENT AND MODIFY AT YOUR OWN RISK
    # url = "https://www.linkedin.com/in/public-profile"
    # 
    # try:
    #     print(f"🕷️ Scraping profile: {url}")
    #     profile = extract_linkedin_profile(url, mock=False)
    #     
    #     print(f"✅ Successfully scraped:")
    #     print(f"   Name: {profile['name']}")
    #     print(f"   Headline: {profile['headline']}")
    #     
    # except Exception as e:
    #     print(f"❌ Scraping failed: {e}")
    
    print("📚 For real scraping, ensure you:")
    print("   1. Have permission to scrape the data")
    print("   2. Respect rate limits (3+ seconds between requests)")
    print("   3. Only scrape publicly available information")
    print("   4. Comply with all applicable laws and ToS")
    
    print()


def example_data_export():
    """Example: Export data to different formats."""
    print("🧪 Example 5: Data Export")
    print("=" * 50)
    
    urls = [
        "https://www.linkedin.com/in/profile1",
        "https://www.linkedin.com/in/profile2"
    ]
    
    extractor = LinkedInProfileExtractor()
    
    try:
        profiles = extractor.extract_multiple_profiles(urls, mock=True)
        
        # Export to JSON
        with open('data/output/example_profiles.json', 'w', encoding='utf-8') as f:
            json.dump(profiles, f, indent=2, ensure_ascii=False)
        
        # Create CSV-ready data
        csv_data = []
        for profile in profiles:
            row = {
                'name': profile.get('name'),
                'headline': profile.get('headline'),
                'location': profile.get('location'),
                'connections_count': profile.get('connections_count'),
                'experience_count': len(profile.get('experience', [])),
                'education_count': len(profile.get('education', [])),
                'skills_count': len(profile.get('skills', []))
            }
            csv_data.append(row)
        
        # Export to CSV (using json for simplicity in this example)
        with open('data/output/example_profiles_summary.json', 'w', encoding='utf-8') as f:
            json.dump(csv_data, f, indent=2)
        
        print("✅ Data exported to:")
        print("   - data/output/example_profiles.json (full data)")
        print("   - data/output/example_profiles_summary.json (summary)")
        
    except Exception as e:
        print(f"❌ Export failed: {e}")
    
    print()


def main():
    """Run all examples."""
    print("🕷️ LinkedIn Profile Scraper - Usage Examples")
    print("=" * 60)
    print()
    
    # Run examples
    example_single_profile()
    example_multiple_profiles()
    example_custom_processing()
    example_real_scraping()
    example_data_export()
    
    print("🎉 All examples completed!")
    print()
    print("💡 Next steps:")
    print("   - Modify examples for your specific use case")
    print("   - Review the README.md for more detailed usage")
    print("   - Check data/output/ for exported files")
    print("   - Always use responsibly and ethically")


if __name__ == "__main__":
    main()
