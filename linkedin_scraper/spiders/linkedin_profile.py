"""LinkedIn profile spider."""

import scrapy
import re
import logging
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from linkedin_scraper.items import (
    LinkedinProfileItem, ExperienceItem, EducationItem, 
    SkillItem, CertificationItem
)

# Add parent directory to path for config import
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import config
except ImportError:
    # Fallback config if import fails
    class Config:
        USER_AGENTS = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        ]
        LINKEDIN_PROFILE_PATTERN = r"https://www\.linkedin\.com/in/[\w\-]+"
    
    config = Config()

logger = logging.getLogger(__name__)


class LinkedinProfileSpider(scrapy.Spider):
    """Spider for scraping LinkedIn profiles."""
    
    name = 'linkedin_profile'
    allowed_domains = ['linkedin.com']
    
    def __init__(self, *args, **kwargs):
        super(LinkedinProfileSpider, self).__init__(*args, **kwargs)
        self.user_agents = config.USER_AGENTS
    
    def start_requests(self):
        """Generate initial requests."""
        # Get URLs from command line arguments or use default
        urls = getattr(self, 'urls', None)
        if urls:
            url_list = urls.split(',')
        else:
            # Default test URLs (replace with actual URLs)
            url_list = [
                'https://www.linkedin.com/in/example1',
                'https://www.linkedin.com/in/example2'
            ]
        
        for url in url_list:
            url = url.strip()
            if self._is_valid_linkedin_url(url):
                yield scrapy.Request(
                    url=url,
                    callback=self.parse_profile,
                    meta={
                        'profile_url': url,
                        'dont_cache': True  # Always get fresh data
                    }
                )
            else:
                logger.warning(f"Invalid LinkedIn URL: {url}")
    
    def _is_valid_linkedin_url(self, url):
        """Validate LinkedIn profile URL."""
        return bool(re.match(config.LINKEDIN_PROFILE_PATTERN, url))
    
    def parse_profile(self, response):
        """Parse LinkedIn profile page."""
        profile_url = response.meta['profile_url']
        
        # Check if we got blocked or redirected
        if 'challenge' in response.url or 'authwall' in response.url:
            logger.warning(f"LinkedIn challenge page detected for {profile_url}")
            return
        
        # Create profile item
        profile = LinkedinProfileItem()
        profile['profile_url'] = profile_url
        
        # Extract basic profile information
        profile['name'] = self._extract_name(response)
        profile['headline'] = self._extract_headline(response)
        profile['location'] = self._extract_location(response)
        profile['summary'] = self._extract_summary(response)
        profile['profile_picture_url'] = self._extract_profile_picture(response)
        profile['connections_count'] = self._extract_connections_count(response)
        profile['follower_count'] = self._extract_follower_count(response)
        
        # Extract experience
        profile['experience'] = self._extract_experience(response)
        
        # Extract education
        profile['education'] = self._extract_education(response)
        
        # Extract skills
        profile['skills'] = self._extract_skills(response)
        
        # Extract certifications
        profile['certifications'] = self._extract_certifications(response)
        
        # Try to extract contact information (usually limited)
        profile['email'] = self._extract_email(response)
        profile['phone'] = self._extract_phone(response)
        
        yield profile
    
    def _extract_name(self, response):
        """Extract profile name."""
        # Multiple selectors to try (LinkedIn changes these frequently)
        selectors = [
            'h1.text-heading-xlarge::text',
            '.pv-text-details__left-panel h1::text',
            '.profile-photo-edit__preview .profile-photo-edit__preview-img-container img::attr(alt)',
            '.pv-top-card--list .pv-top-card--list-bullet:first-child::text'
        ]
        
        for selector in selectors:
            name = response.css(selector).get()
            if name:
                return name.strip()
        
        # Fallback: try to extract from page title
        title = response.css('title::text').get()
        if title:
            # LinkedIn titles usually format as "Name | LinkedIn"
            name_match = re.match(r'^(.+?)\s*\|', title)
            if name_match:
                return name_match.group(1).strip()
        
        return None
    
    def _extract_headline(self, response):
        """Extract profile headline."""
        selectors = [
            '.text-body-medium.break-words::text',
            '.pv-text-details__left-panel .text-body-medium::text',
            '.pv-top-card .pv-top-card--list .pv-top-card--list-bullet:nth-child(2)::text'
        ]
        
        for selector in selectors:
            headline = response.css(selector).get()
            if headline:
                return headline.strip()
        
        return None
    
    def _extract_location(self, response):
        """Extract profile location."""
        selectors = [
            '.text-body-small.inline.t-black--light.break-words::text',
            '.pv-text-details__left-panel .text-body-small::text',
            '.pv-top-card--list .pv-top-card--list-bullet:last-child::text'
        ]
        
        for selector in selectors:
            location = response.css(selector).get()
            if location:
                return location.strip()
        
        return None
    
    def _extract_summary(self, response):
        """Extract profile summary/about section."""
        # Try to find the about section
        about_selectors = [
            '#about ~ .pv-shared-text-with-see-more .inline-show-more-text::text',
            '.pv-about__text .inline-show-more-text::text',
            '.pv-about-section .pv-about__text::text'
        ]
        
        for selector in about_selectors:
            summary_parts = response.css(selector).getall()
            if summary_parts:
                return ' '.join(part.strip() for part in summary_parts)
        
        return None
    
    def _extract_profile_picture(self, response):
        """Extract profile picture URL."""
        selectors = [
            '.pv-top-card__photo img::attr(src)',
            '.profile-photo-edit__preview img::attr(src)',
            '.pv-top-card--photo img::attr(src)'
        ]
        
        for selector in selectors:
            img_url = response.css(selector).get()
            if img_url:
                return img_url
        
        return None
    
    def _extract_connections_count(self, response):
        """Extract connections count."""
        # LinkedIn often shows connections in various formats
        connection_text = response.css('.pv-top-card--list-bullet::text').getall()
        for text in connection_text:
            if 'connection' in text.lower():
                numbers = re.findall(r'\d+', text)
                if numbers:
                    return int(numbers[0])
        
        return None
    
    def _extract_follower_count(self, response):
        """Extract follower count."""
        follower_text = response.css('.pv-top-card--list-bullet::text').getall()
        for text in follower_text:
            if 'follower' in text.lower():
                numbers = re.findall(r'\d+', text)
                if numbers:
                    return int(numbers[0])
        
        return None
    
    def _extract_experience(self, response):
        """Extract work experience."""
        experience_list = []
        
        # Find experience section
        experience_items = response.css('.pv-profile-section.experience-section .pv-entity__summary-info')
        
        for item in experience_items:
            exp = ExperienceItem()
            
            # Company name and job title are often combined
            title_company = item.css('.pv-entity__summary-info-v2 h3::text').get()
            if title_company:
                exp['job_title'] = title_company.strip()
            
            company = item.css('.pv-entity__secondary-title::text').get()
            if company:
                exp['company_name'] = company.strip()
            
            # Duration
            duration = item.css('.pv-entity__bullet-item-v2::text').get()
            if duration:
                exp['duration'] = duration.strip()
                # Try to parse start and end dates
                dates = self._parse_date_range(duration)
                if dates:
                    exp['start_date'], exp['end_date'] = dates
            
            # Location
            location = item.css('.pv-entity__location span::text').get()
            if location:
                exp['location'] = location.strip()
            
            # Description
            description = item.css('.pv-entity__description::text').get()
            if description:
                exp['description'] = description.strip()
            
            experience_list.append(dict(exp))
        
        return experience_list
    
    def _extract_education(self, response):
        """Extract education information."""
        education_list = []
        
        education_items = response.css('.pv-profile-section.education-section .pv-entity__summary-info')
        
        for item in education_items:
            edu = EducationItem()
            
            # School name
            school = item.css('h3 .pv-entity__school-name::text').get()
            if school:
                edu['school_name'] = school.strip()
            
            # Degree and field of study
            degree_field = item.css('.pv-entity__degree-name .pv-entity__comma-item::text').getall()
            if degree_field:
                if len(degree_field) >= 1:
                    edu['degree'] = degree_field[0].strip()
                if len(degree_field) >= 2:
                    edu['field_of_study'] = degree_field[1].strip()
            
            # Duration
            duration = item.css('.pv-entity__dates span::text').get()
            if duration:
                dates = self._parse_date_range(duration)
                if dates:
                    edu['start_date'], edu['end_date'] = dates
            
            education_list.append(dict(edu))
        
        return education_list
    
    def _extract_skills(self, response):
        """Extract skills."""
        skills_list = []
        
        skill_items = response.css('.pv-skill-category-entity .pv-skill-category-entity__name span::text').getall()
        
        for skill_name in skill_items:
            if skill_name.strip():
                skill = SkillItem()
                skill['skill_name'] = skill_name.strip()
                # Endorsement count is often not visible without login
                skill['endorsement_count'] = None
                skills_list.append(dict(skill))
        
        return skills_list
    
    def _extract_certifications(self, response):
        """Extract certifications."""
        certifications_list = []
        
        cert_items = response.css('.pv-profile-section.certifications-section .pv-entity__summary-info')
        
        for item in cert_items:
            cert = CertificationItem()
            
            # Certification name
            name = item.css('h3::text').get()
            if name:
                cert['name'] = name.strip()
            
            # Issuing organization
            org = item.css('.pv-entity__secondary-title::text').get()
            if org:
                cert['issuing_organization'] = org.strip()
            
            # Dates
            date_text = item.css('.pv-entity__bullet-item::text').get()
            if date_text:
                # Parse issue and expiration dates
                pass  # Implement date parsing logic
            
            certifications_list.append(dict(cert))
        
        return certifications_list
    
    def _extract_email(self, response):
        """Extract email (usually not available without login)."""
        # LinkedIn rarely shows email addresses publicly
        # This is mostly a placeholder for future enhancement
        return None
    
    def _extract_phone(self, response):
        """Extract phone number (usually not available without login)."""
        # LinkedIn rarely shows phone numbers publicly
        return None
    
    def _parse_date_range(self, date_string):
        """Parse date range string into start and end dates."""
        # This is a simplified parser - implement more robust date parsing
        if not date_string:
            return None
        
        # Example: "Jan 2020 - Present" or "2018 - 2022"
        if ' - ' in date_string:
            parts = date_string.split(' - ')
            start_date = parts[0].strip()
            end_date = parts[1].strip() if parts[1].strip().lower() != 'present' else None
            return start_date, end_date
        
        return None
