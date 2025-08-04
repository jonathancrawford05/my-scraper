"""Scrapy settings for linkedin_scraper project."""

import sys
from pathlib import Path

# Add parent directory to path so we can import config
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import config
except ImportError:
    # Fallback configuration if config.py not found
    class Config:
        DEFAULT_DELAY = 3
        RANDOMIZE_DELAY = 1.5
        CONCURRENT_REQUESTS = 1
        LOG_LEVEL = 'INFO'
        LOG_FILE = 'data/output/linkedin_scraper.log'
        DOWNLOAD_TIMEOUT = 60
        CACHE_ENABLED = True
        CACHE_EXPIRY_SECONDS = 3600
    
    config = Config()

BOT_NAME = 'linkedin_scraper'

SPIDER_MODULES = ['linkedin_scraper.spiders']
NEWSPIDER_MODULE = 'linkedin_scraper.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False  # LinkedIn blocks scraping in robots.txt

# Configure a delay for requests (be respectful)
DOWNLOAD_DELAY = config.DEFAULT_DELAY
RANDOMIZE_DOWNLOAD_DELAY = config.RANDOMIZE_DELAY

# The download delay setting will honor only one of:
CONCURRENT_REQUESTS = config.CONCURRENT_REQUESTS
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# Disable cookies (enabled by default)
COOKIES_ENABLED = True

# Override the default request headers
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
    'Accept-Encoding': 'gzip, deflate',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# Enable or disable spider middlewares
SPIDER_MIDDLEWARES = {
    'linkedin_scraper.middlewares.LinkedinScraperSpiderMiddleware': 543,
}

# Enable or disable downloader middlewares
DOWNLOADER_MIDDLEWARES = {
    'linkedin_scraper.middlewares.LinkedinScraperDownloaderMiddleware': 543,
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    'scrapy_user_agents.middlewares.RandomUserAgentMiddleware': 400,
}

# Configure pipelines for processing scraped data
ITEM_PIPELINES = {
    'linkedin_scraper.pipelines.DataCleaningPipeline': 300,
    'linkedin_scraper.pipelines.DataValidationPipeline': 400,
    'linkedin_scraper.pipelines.JsonExportPipeline': 500,
}

# Enable autothrottling
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 60
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching
HTTPCACHE_ENABLED = config.CACHE_ENABLED
HTTPCACHE_EXPIRATION_SECS = config.CACHE_EXPIRY_SECONDS
HTTPCACHE_DIR = 'data/output/httpcache'
HTTPCACHE_IGNORE_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# Configure logging
LOG_LEVEL = config.LOG_LEVEL
LOG_FILE = config.LOG_FILE

# Configure request timeout
DOWNLOAD_TIMEOUT = config.DOWNLOAD_TIMEOUT

# Configure retry settings
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# User agent rotation
RANDOM_UA_PER_PROXY = True

# Telnet Console (enabled by default)
TELNETCONSOLE_ENABLED = False

# Set settings whose default value is deprecated to a future-proof value
REQUEST_FINGERPRINTER_IMPLEMENTATION = '2.7'
TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'
FEED_EXPORT_ENCODING = 'utf-8'
