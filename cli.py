#!/usr/bin/env python3
"""
LinkedIn Profile Scraper CLI Tool

A command-line interface for the LinkedIn profile scraper.
"""

import argparse
import json
import sys
import time
from pathlib import Path
from datetime import datetime

from linkedin_extractor import LinkedInProfileExtractor


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="LinkedIn Profile Scraper - Extract LinkedIn profile data ethically",
        epilog="Example: python cli.py --url 'https://www.linkedin.com/in/example' --mock"
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        '--url', '-u',
        type=str,
        help='Single LinkedIn profile URL to scrape'
    )
    input_group.add_argument(
        '--urls', '-ul',
        type=str,
        help='Comma-separated list of LinkedIn profile URLs'
    )
    input_group.add_argument(
        '--file', '-f',
        type=str,
        help='File containing LinkedIn profile URLs (one per line)'
    )
    
    # Scraping options
    parser.add_argument(
        '--mock', '-m',
        action='store_true',
        help='Use mock data instead of real scraping (for testing)'
    )
    
    parser.add_argument(
        '--delay', '-d',
        type=float,
        default=3.0,
        help='Delay between requests in seconds (default: 3.0)'
    )
    
    parser.add_argument(
        '--max-concurrent', '-c',
        type=int,
        default=1,
        help='Maximum concurrent requests (default: 1, be respectful!)'
    )
    
    # Output options
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output file path (default: auto-generated)'
    )
    
    parser.add_argument(
        '--format', '-fmt',
        choices=['json', 'csv', 'txt'],
        default='json',
        help='Output format (default: json)'
    )
    
    parser.add_argument(
        '--pretty', '-p',
        action='store_true',
        help='Pretty print JSON output'
    )
    
    # Logging options
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose logging'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress all output except results'
    )
    
    # Validation options
    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate URLs before processing'
    )
    
    parser.add_argument(
        '--continue-on-error',
        action='store_true',
        help='Continue processing other URLs if one fails'
    )
    
    return parser.parse_args()


def load_urls_from_file(file_path):
    """Load URLs from a text file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return urls
    except FileNotFoundError:
        print(f"❌ Error: File not found: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error reading file {file_path}: {e}")
        sys.exit(1)


def validate_url(url):
    """Validate LinkedIn profile URL."""
    from linkedin_scraper.utils.scraping_utils import ScrapingUtils
    return ScrapingUtils.is_linkedin_url(url)


def format_profile_summary(profile):
    """Format profile data for display."""
    name = profile.get('name', 'Unknown')
    headline = profile.get('headline', 'No headline')
    location = profile.get('location', 'No location')
    experience_count = len(profile.get('experience', []))
    
    return f"{name} | {headline} | {location} | {experience_count} positions"


def save_results(profiles, output_path, format_type, pretty=False):
    """Save results to file."""
    try:
        if format_type == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                if pretty:
                    json.dump(profiles, f, indent=2, ensure_ascii=False)
                else:
                    json.dump(profiles, f, ensure_ascii=False)
        
        elif format_type == 'csv':
            import csv
            
            if not profiles:
                return
            
            # Flatten profile data for CSV
            fieldnames = ['name', 'headline', 'location', 'profile_url', 'connections_count', 
                         'experience_count', 'education_count', 'skills_count']
            
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for profile in profiles:
                    row = {
                        'name': profile.get('name', ''),
                        'headline': profile.get('headline', ''),
                        'location': profile.get('location', ''),
                        'profile_url': profile.get('profile_url', ''),
                        'connections_count': profile.get('connections_count', 0),
                        'experience_count': len(profile.get('experience', [])),
                        'education_count': len(profile.get('education', [])),
                        'skills_count': len(profile.get('skills', []))
                    }
                    writer.writerow(row)
        
        elif format_type == 'txt':
            with open(output_path, 'w', encoding='utf-8') as f:
                for i, profile in enumerate(profiles, 1):
                    f.write(f"Profile {i}:\n")
                    f.write(f"  Name: {profile.get('name', 'Unknown')}\n")
                    f.write(f"  Headline: {profile.get('headline', 'No headline')}\n")
                    f.write(f"  Location: {profile.get('location', 'No location')}\n")
                    f.write(f"  URL: {profile.get('profile_url', 'No URL')}\n")
                    f.write(f"  Experience: {len(profile.get('experience', []))} positions\n")
                    f.write(f"  Education: {len(profile.get('education', []))} entries\n")
                    f.write(f"  Skills: {len(profile.get('skills', []))} skills\n")
                    f.write("\n" + "-" * 50 + "\n\n")
        
        return True
    
    except Exception as e:
        print(f"❌ Error saving results: {e}")
        return False


def main():
    """Main CLI function."""
    args = parse_arguments()
    
    # Setup logging level
    if args.verbose:
        import logging
        logging.basicConfig(level=logging.DEBUG)
    elif args.quiet:
        import logging
        logging.basicConfig(level=logging.ERROR)
    
    # Collect URLs
    urls = []
    
    if args.url:
        urls = [args.url]
    elif args.urls:
        urls = [url.strip() for url in args.urls.split(',')]
    elif args.file:
        urls = load_urls_from_file(args.file)
    
    if not urls:
        print("❌ Error: No URLs provided")
        sys.exit(1)
    
    # Validate URLs if requested
    if args.validate and not args.mock:
        if not args.quiet:
            print(f"🔍 Validating {len(urls)} URLs...")
        
        valid_urls = []
        for url in urls:
            if validate_url(url):
                valid_urls.append(url)
                if args.verbose:
                    print(f"✅ Valid: {url}")
            else:
                if not args.quiet:
                    print(f"❌ Invalid: {url}")
                if not args.continue_on_error:
                    sys.exit(1)
        
        urls = valid_urls
        if not urls:
            print("❌ Error: No valid URLs found")
            sys.exit(1)
    
    # Setup extractor
    extractor = LinkedInProfileExtractor()
    
    # Extract profiles
    if not args.quiet:
        print(f"🕷️ Extracting {len(urls)} profile{'s' if len(urls) > 1 else ''}...")
        if args.mock:
            print("🧪 Using mock data (test mode)")
    
    start_time = time.time()
    
    try:
        if len(urls) == 1:
            # Single profile
            profile = extractor.extract_linkedin_profile(urls[0], mock=args.mock)
            profiles = [profile]
        else:
            # Multiple profiles
            profiles = extractor.extract_multiple_profiles(urls, mock=args.mock)
        
        end_time = time.time()
        
        # Display results
        if not args.quiet:
            print(f"✅ Successfully extracted {len(profiles)} profile{'s' if len(profiles) > 1 else ''}")
            print(f"⏱️ Time taken: {end_time - start_time:.2f} seconds")
            print()
            
            for i, profile in enumerate(profiles, 1):
                print(f"  {i}. {format_profile_summary(profile)}")
            print()
        
        # Save results
        if args.output:
            output_path = args.output
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"data/output/profiles_{timestamp}.{args.format}"
        
        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        if save_results(profiles, output_path, args.format, args.pretty):
            if not args.quiet:
                print(f"💾 Results saved to: {output_path}")
        
        # Print to stdout if no output file and not quiet
        if not args.output and not args.quiet:
            if args.format == 'json':
                if args.pretty:
                    print(json.dumps(profiles, indent=2, ensure_ascii=False))
                else:
                    print(json.dumps(profiles, ensure_ascii=False))
    
    except KeyboardInterrupt:
        print("\n⏹️ Interrupted by user")
        sys.exit(1)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
