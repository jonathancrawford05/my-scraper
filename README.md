# LinkedIn Profile Scraper

A modular, ethical LinkedIn profile data extractor built with Scrapy as an alternative to ProxyCurl.

## 🚨 Important Note

ProxyCurl was permanently shut down in July 2025 following legal action by LinkedIn. This project provides an open-source alternative using Scrapy for educational and legitimate business purposes.

## ⚠️ Legal Disclaimer

This tool is for educational and legitimate business purposes only. Users are responsible for:
- Complying with LinkedIn's Terms of Service
- Respecting data privacy laws (GDPR, CCPA, etc.)
- Only scraping publicly available data
- Using reasonable rate limits to avoid overloading LinkedIn's servers

## Features

- 🕷️ **Scrapy-based**: Built on the robust Scrapy framework
- 🔄 **Rate Limiting**: Respectful scraping with configurable delays
- 🎭 **Anti-Detection**: User agent rotation and human-like behavior
- 📊 **Data Validation**: Built-in data cleaning and validation
- 🧪 **Mock Mode**: Test with mock data without actual scraping
- 📈 **Scalable**: Support for batch processing multiple profiles
- 🛡️ **Error Handling**: Robust error handling and retry logic
- 📝 **Comprehensive Logging**: Detailed logging for debugging

## Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd linkedin-scraper
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables (optional):**
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Quick Start

### Basic Usage

```python
from linkedin_extractor import extract_linkedin_profile

# Extract with mock data (for testing)
profile = extract_linkedin_profile(
    "https://www.linkedin.com/in/example-profile",
    mock=True
)

# Extract real data (use responsibly)
profile = extract_linkedin_profile(
    "https://www.linkedin.com/in/example-profile",
    mock=False
)

print(profile['name'])
print(profile['headline'])
```

### Command Line Usage

```bash
# Test with mock data
python linkedin_extractor.py "https://www.linkedin.com/in/example" --mock

# Extract real profile (use responsibly)
python linkedin_extractor.py "https://www.linkedin.com/in/example"
```

### Using Scrapy Directly

```bash
# Run the spider directly
scrapy crawl linkedin_profile -a urls="https://www.linkedin.com/in/example1,https://www.linkedin.com/in/example2"

# Save to specific file
scrapy crawl linkedin_profile -a urls="https://www.linkedin.com/in/example" -o profiles.json
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Logging
LOG_LEVEL=INFO

# Rate limiting (requests per minute)
DEFAULT_DELAY=3
CONCURRENT_REQUESTS=1

# Proxy settings (optional)
PROXY_LIST=http://proxy1:8080,http://proxy2:8080

# API keys (for future integrations)
SCRAPING_API_KEY=your_api_key_here
```

### Configuration Files

Main configuration is in `config.py`:

```python
# Rate limiting
DEFAULT_DELAY = 3  # seconds between requests
RANDOMIZE_DELAY = 0.5 * DEFAULT_DELAY
CONCURRENT_REQUESTS = 1

# Output formats
OUTPUT_FORMATS = ["json", "csv", "xlsx"]
DEFAULT_OUTPUT_FORMAT = "json"
```

## Usage Examples

### Extract Single Profile

```python
from linkedin_extractor import LinkedInProfileExtractor

extractor = LinkedInProfileExtractor()

# Mock data for testing
profile = extractor.extract_linkedin_profile(
    "https://www.linkedin.com/in/test-profile",
    mock=True
)

print(f"Name: {profile['name']}")
print(f"Headline: {profile['headline']}")
print(f"Experience: {len(profile.get('experience', []))} positions")
```

### Extract Multiple Profiles

```python
urls = [
    "https://www.linkedin.com/in/profile1",
    "https://www.linkedin.com/in/profile2",
    "https://www.linkedin.com/in/profile3"
]

profiles = extractor.extract_multiple_profiles(urls, mock=True)

for profile in profiles:
    print(f"{profile['name']} - {profile['headline']}")
```

### Custom Scrapy Settings

```python
# Create custom settings
custom_settings = {
    'DOWNLOAD_DELAY': 5,  # 5 seconds between requests
    'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
    'CONCURRENT_REQUESTS': 1,
    'LOG_LEVEL': 'DEBUG'
}

# Run with custom settings
import subprocess
subprocess.run([
    'scrapy', 'crawl', 'linkedin_profile',
    '-a', 'urls=https://www.linkedin.com/in/example',
    '-s', 'DOWNLOAD_DELAY=5',
    '-s', 'LOG_LEVEL=DEBUG'
])
```

## Data Structure

The extracted profile data follows this structure:

```json
{
  "name": "John Smith",
  "headline": "Senior Software Engineer at TechCorp",
  "location": "San Francisco, CA",
  "summary": "Experienced software engineer...",
  "profile_picture_url": "https://media.licdn.com/...",
  "profile_url": "https://www.linkedin.com/in/johnsmith",
  "connections_count": 500,
  "follower_count": 1250,
  "experience": [
    {
      "company_name": "TechCorp",
      "job_title": "Senior Software Engineer",
      "employment_type": "Full-time",
      "start_date": "2021-03-01",
      "end_date": null,
      "description": "Lead full-stack development...",
      "location": "San Francisco, CA",
      "duration": "2 years 10 months"
    }
  ],
  "education": [...],
  "skills": [...],
  "certifications": [...],
  "scraped_at": "2025-01-01T12:00:00Z",
  "scraper_version": "1.0.0"
}
```

## Testing

### Run Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python tests/test_extractor.py

# Quick mock test
python tests/test_extractor.py mock
```

### Mock Data Testing

The project includes comprehensive mock data for testing:

```python
# Test with mock data
result = extract_linkedin_profile(
    "https://www.linkedin.com/in/test",
    mock=True
)
```

## Rate Limiting & Ethics

### Built-in Rate Limiting

- **Default delay**: 3 seconds between requests
- **Random delay**: ±1.5 seconds variation
- **Concurrent requests**: Limited to 1 by default
- **Auto-throttling**: Automatically adjusts based on response times

### Ethical Guidelines

1. **Respect robots.txt**: Although we set `ROBOTSTXT_OBEY = False`, use responsibly
2. **Public data only**: Only scrape publicly visible information
3. **Rate limiting**: Never overwhelm LinkedIn's servers
4. **Data privacy**: Comply with GDPR, CCPA, and other privacy laws
5. **Terms of service**: Be aware that scraping may violate LinkedIn's ToS

## Advanced Usage

### Custom Data Processing

```python
from linkedin_scraper.pipelines import DataCleaningPipeline

# Custom data cleaning
pipeline = DataCleaningPipeline()
cleaned_item = pipeline.process_item(raw_item, spider)
```

### Proxy Rotation

```python
# Configure proxy rotation in settings
DOWNLOADER_MIDDLEWARES = {
    'linkedin_scraper.middlewares.ProxyMiddleware': 350,
}

# Set proxy list in config
PROXY_LIST = [
    'http://proxy1:8080',
    'http://proxy2:8080'
]
```

### Custom User Agents

```python
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
]
```

## Troubleshooting

### Common Issues

1. **No data extracted**
   - Check if profile URL is public
   - Verify URL format
   - Check logs for blocking/captcha detection

2. **Rate limiting errors**
   - Increase `DOWNLOAD_DELAY`
   - Reduce `CONCURRENT_REQUESTS`
   - Use proxy rotation

3. **Import errors**
   - Ensure all dependencies are installed
   - Check Python path includes project directory

### Debug Mode

```bash
# Run with debug logging
scrapy crawl linkedin_profile -a urls="https://www.linkedin.com/in/example" -L DEBUG
```

### Log Analysis

Check logs in `data/output/linkedin_scraper.log`:

```bash
tail -f data/output/linkedin_scraper.log
```

## Project Structure

```
linkedin-scraper/
├── linkedin_scraper/           # Main scraper package
│   ├── spiders/               # Scrapy spiders
│   │   └── linkedin_profile.py
│   ├── utils/                 # Utility modules
│   │   ├── data_utils.py      # Data processing utilities
│   │   └── scraping_utils.py  # Scraping utilities
│   ├── items.py               # Data structures
│   ├── middlewares.py         # Scrapy middlewares
│   ├── pipelines.py           # Data processing pipelines
│   └── settings.py            # Scrapy settings
├── data/                      # Data directory
│   ├── mock/                  # Mock data files
│   └── output/                # Output files
├── tests/                     # Test files
├── config.py                  # Configuration
├── linkedin_extractor.py      # Main extractor module
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## License

This project is for educational purposes. Users are responsible for compliance with all applicable laws and terms of service.

## Alternatives

If you need a commercial solution, consider:
- **Bright Data**: Legal data collection with court-proven compliance
- **ScrapIn**: Real-time LinkedIn scraper API
- **People Data Labs**: Pre-collected professional data

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs in `data/output/`
3. Create an issue with detailed information

---

**Disclaimer**: This tool is provided as-is for educational purposes. Users are responsible for ensuring their use complies with all applicable laws and terms of service.
