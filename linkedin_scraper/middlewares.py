"""Define spider and downloader middlewares."""

import random
import logging
import scrapy
from scrapy.http import HtmlResponse
from scrapy.exceptions import NotConfigured
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message
import config

logger = logging.getLogger(__name__)


class LinkedinScraperSpiderMiddleware:
    """Spider middleware for LinkedIn scraper."""

    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=scrapy.signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        """Process spider input."""
        return None

    def process_spider_output(self, response, result, spider):
        """Process spider output."""
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        """Process spider exceptions."""
        logger.error(f"Spider exception: {exception} for {response.url}")

    def process_start_requests(self, start_requests, spider):
        """Process start requests."""
        for r in start_requests:
            yield r

    def spider_opened(self, spider):
        """Called when spider is opened."""
        spider.logger.info('Spider opened: %s' % spider.name)


class LinkedinScraperDownloaderMiddleware:
    """Downloader middleware for LinkedIn scraper."""

    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=scrapy.signals.spider_opened)
        return s

    def process_request(self, request, spider):
        """Process download requests."""
        # Add random user agent
        if hasattr(spider, 'user_agents'):
            ua = random.choice(spider.user_agents)
            request.headers['User-Agent'] = ua
        
        return None

    def process_response(self, request, response, spider):
        """Process download responses."""
        # Handle LinkedIn-specific responses
        if response.status == 429:  # Rate limited
            logger.warning(f"Rate limited for {request.url}")
            spider.crawler.stats.inc_value('linkedin/rate_limited')
        
        return response

    def process_exception(self, request, exception, spider):
        """Process download exceptions."""
        logger.error(f"Download exception: {exception} for {request.url}")

    def spider_opened(self, spider):
        """Called when spider is opened."""
        spider.logger.info('Spider opened: %s' % spider.name)


class UserAgentMiddleware:
    """Rotate user agents to avoid detection."""
    
    def __init__(self):
        self.user_agents = config.USER_AGENTS
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def process_request(self, request, spider):
        """Add random user agent to request."""
        ua = random.choice(self.user_agents)
        request.headers['User-Agent'] = ua
        return None


class ProxyMiddleware:
    """Rotate proxies for requests."""
    
    def __init__(self):
        self.proxies = config.PROXY_LIST
        if not self.proxies:
            raise NotConfigured('No proxy list configured')
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls()
    
    def process_request(self, request, spider):
        """Add random proxy to request."""
        if self.proxies:
            proxy = random.choice(self.proxies)
            request.meta['proxy'] = proxy
        return None


class LinkedInRetryMiddleware(RetryMiddleware):
    """Custom retry middleware for LinkedIn-specific errors."""
    
    def process_response(self, request, response, spider):
        """Process response and decide whether to retry."""
        if response.status in [429, 999]:  # LinkedIn-specific status codes
            reason = response_status_message(response.status)
            logger.warning(f"Retrying {request.url} (status {response.status}): {reason}")
            return self._retry(request, reason, spider) or response
        
        return super().process_response(request, response, spider)


class AntiDetectionMiddleware:
    """Middleware to avoid detection by LinkedIn."""
    
    def process_request(self, request, spider):
        """Add headers to avoid detection."""
        # Add common browser headers
        request.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })
        
        # Add random delay to make requests look more human-like
        delay = random.uniform(1, 5)
        request.meta['download_delay'] = delay
        
        return None
