"""Scraping utilities and helpers."""

import random
import time
import logging
from typing import List, Dict, Optional, Any
from urllib.parse import urljoin, urlparse
import requests
from fake_useragent import UserAgent

logger = logging.getLogger(__name__)


class ScrapingUtils:
    """Utilities for web scraping."""
    
    @staticmethod
    def get_random_user_agent() -> str:
        """Get a random user agent."""
        try:
            ua = UserAgent()
            return ua.random
        except:
            # Fallback user agents
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            ]
            return random.choice(user_agents)
    
    @staticmethod
    def get_random_delay(min_delay: float = 1.0, max_delay: float = 5.0) -> float:
        """Get a random delay to make scraping look more human-like."""
        return random.uniform(min_delay, max_delay)
    
    @staticmethod
    def is_linkedin_url(url: str) -> bool:
        """Check if URL is a LinkedIn URL."""
        if not url:
            return False
        
        parsed = urlparse(url)
        return parsed.netloc.endswith('linkedin.com')
    
    @staticmethod
    def clean_linkedin_url(url: str) -> str:
        """Clean and normalize LinkedIn URL."""
        if not url:
            return url
        
        # Remove query parameters and fragments
        parsed = urlparse(url)
        clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        
        # Remove trailing slash
        if clean_url.endswith('/'):
            clean_url = clean_url[:-1]
        
        return clean_url
    
    @staticmethod
    def extract_profile_id(url: str) -> Optional[str]:
        """Extract profile ID from LinkedIn URL."""
        if not ScrapingUtils.is_linkedin_url(url):
            return None
        
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        if len(path_parts) >= 2 and path_parts[0] == 'in':
            return path_parts[1]
        
        return None


class RequestUtils:
    """Utilities for making HTTP requests."""
    
    @staticmethod
    def make_request(url: str, headers: Optional[Dict[str, str]] = None, 
                    timeout: int = 30, max_retries: int = 3) -> Optional[requests.Response]:
        """Make HTTP request with retries."""
        if not headers:
            headers = {
                'User-Agent': ScrapingUtils.get_random_user_agent(),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
        
        for attempt in range(max_retries):
            try:
                response = requests.get(url, headers=headers, timeout=timeout)
                
                if response.status_code == 200:
                    return response
                elif response.status_code == 429:  # Rate limited
                    logger.warning(f"Rate limited for {url}, attempt {attempt + 1}")
                    time.sleep(ScrapingUtils.get_random_delay(5, 15))
                else:
                    logger.warning(f"HTTP {response.status_code} for {url}")
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error for {url}: {e}")
                
                if attempt < max_retries - 1:
                    time.sleep(ScrapingUtils.get_random_delay(2, 8))
        
        return None


class LinkedInUtils:
    """LinkedIn-specific utilities."""
    
    @staticmethod
    def is_profile_accessible(url: str) -> bool:
        """Check if LinkedIn profile is accessible."""
        response = RequestUtils.make_request(url)
        
        if not response:
            return False
        
        # Check for common LinkedIn blocking indicators
        blocking_indicators = [
            'authwall',
            'challenge',
            'captcha',
            'blocked',
            'unavailable'
        ]
        
        content = response.text.lower()
        for indicator in blocking_indicators:
            if indicator in content:
                logger.warning(f"Profile blocked or inaccessible: {url}")
                return False
        
        return True
    
    @staticmethod
    def extract_csrf_token(response_text: str) -> Optional[str]:
        """Extract CSRF token from LinkedIn page."""
        import re
        
        # LinkedIn CSRF token patterns
        patterns = [
            r'"csrfToken":"([^"]+)"',
            r'csrfToken["\']:\s*["\']([^"\']+)["\']',
            r'name="csrfToken"\s+value="([^"]+)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, response_text)
            if match:
                return match.group(1)
        
        return None
    
    @staticmethod
    def build_profile_url(profile_id: str) -> str:
        """Build LinkedIn profile URL from profile ID."""
        return f"https://www.linkedin.com/in/{profile_id}"
    
    @staticmethod
    def extract_company_url(company_name: str) -> str:
        """Build LinkedIn company URL from company name."""
        # This is a simplified version - in reality, you'd need to search for the company
        company_slug = company_name.lower().replace(' ', '-').replace('&', 'and')
        return f"https://www.linkedin.com/company/{company_slug}"


class ProxyRotator:
    """Rotate through a list of proxies."""
    
    def __init__(self, proxy_list: List[str]):
        self.proxy_list = proxy_list
        self.current_index = 0
        self.failed_proxies = set()
    
    def get_next_proxy(self) -> Optional[str]:
        """Get the next working proxy."""
        if not self.proxy_list:
            return None
        
        attempts = 0
        while attempts < len(self.proxy_list):
            proxy = self.proxy_list[self.current_index]
            self.current_index = (self.current_index + 1) % len(self.proxy_list)
            
            if proxy not in self.failed_proxies:
                return proxy
            
            attempts += 1
        
        # All proxies failed, reset and try again
        self.failed_proxies.clear()
        return self.proxy_list[0] if self.proxy_list else None
    
    def mark_proxy_failed(self, proxy: str):
        """Mark a proxy as failed."""
        self.failed_proxies.add(proxy)
        logger.warning(f"Proxy marked as failed: {proxy}")
    
    def get_proxy_dict(self, proxy: str) -> Dict[str, str]:
        """Convert proxy string to dict format for requests."""
        return {
            'http': proxy,
            'https': proxy
        }


class RateLimiter:
    """Rate limiting functionality."""
    
    def __init__(self, requests_per_minute: int = 30):
        self.requests_per_minute = requests_per_minute
        self.request_times = []
    
    def wait_if_needed(self):
        """Wait if we're hitting rate limits."""
        now = time.time()
        
        # Remove requests older than 1 minute
        self.request_times = [t for t in self.request_times if now - t < 60]
        
        if len(self.request_times) >= self.requests_per_minute:
            # Calculate how long to wait
            oldest_request = min(self.request_times)
            wait_time = 60 - (now - oldest_request)
            
            if wait_time > 0:
                logger.info(f"Rate limiting: waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
        
        self.request_times.append(now)


class SessionManager:
    """Manage HTTP sessions for scraping."""
    
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with appropriate headers and settings."""
        self.session.headers.update({
            'User-Agent': ScrapingUtils.get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Configure retries
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def get(self, url: str, **kwargs) -> Optional[requests.Response]:
        """Make GET request using session."""
        try:
            # Add random delay
            time.sleep(ScrapingUtils.get_random_delay(1, 3))
            
            response = self.session.get(url, **kwargs)
            return response
        except Exception as e:
            logger.error(f"Session request error: {e}")
            return None
    
    def close(self):
        """Close the session."""
        self.session.close()


class ScrapingProfiler:
    """Profile scraping performance."""
    
    def __init__(self):
        self.stats = {
            'requests_made': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'rate_limited': 0,
            'profiles_scraped': 0,
            'start_time': time.time(),
            'response_times': []
        }
    
    def record_request(self, success: bool, response_time: float, rate_limited: bool = False):
        """Record request statistics."""
        self.stats['requests_made'] += 1
        self.stats['response_times'].append(response_time)
        
        if success:
            self.stats['successful_requests'] += 1
        else:
            self.stats['failed_requests'] += 1
        
        if rate_limited:
            self.stats['rate_limited'] += 1
    
    def record_profile_scraped(self):
        """Record successful profile scrape."""
        self.stats['profiles_scraped'] += 1
    
    def get_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        runtime = time.time() - self.stats['start_time']
        avg_response_time = sum(self.stats['response_times']) / len(self.stats['response_times']) if self.stats['response_times'] else 0
        
        success_rate = (self.stats['successful_requests'] / self.stats['requests_made']) * 100 if self.stats['requests_made'] > 0 else 0
        
        return {
            'runtime_seconds': runtime,
            'requests_made': self.stats['requests_made'],
            'success_rate_percent': success_rate,
            'profiles_scraped': self.stats['profiles_scraped'],
            'average_response_time': avg_response_time,
            'rate_limited_count': self.stats['rate_limited']
        }
