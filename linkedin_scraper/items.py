"""Define data structures for scraped items."""

import scrapy
from itemloaders.processors import TakeFirst, MapCompose, Join
from w3lib.html import remove_tags


def clean_text(value):
    """Clean text by removing extra whitespace and HTML tags."""
    if value:
        return remove_tags(value).strip()
    return value


class LinkedinProfileItem(scrapy.Item):
    """LinkedIn profile data item."""
    
    # Basic profile information
    name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    headline = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    location = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    summary = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    profile_picture_url = scrapy.Field(
        output_processor=TakeFirst()
    )
    profile_url = scrapy.Field(
        output_processor=TakeFirst()
    )
    connections_count = scrapy.Field(
        output_processor=TakeFirst()
    )
    follower_count = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Experience information
    experience = scrapy.Field()
    
    # Education information
    education = scrapy.Field()
    
    # Skills information
    skills = scrapy.Field()
    
    # Certifications
    certifications = scrapy.Field()
    
    # Contact information (if available)
    email = scrapy.Field(
        output_processor=TakeFirst()
    )
    phone = scrapy.Field(
        output_processor=TakeFirst()
    )
    
    # Metadata
    scraped_at = scrapy.Field(
        output_processor=TakeFirst()
    )
    scraper_version = scrapy.Field(
        output_processor=TakeFirst()
    )


class ExperienceItem(scrapy.Item):
    """Work experience item."""
    
    company_name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    job_title = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    employment_type = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    start_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    end_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    description = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    location = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    duration = scrapy.Field(
        output_processor=TakeFirst()
    )


class EducationItem(scrapy.Item):
    """Education item."""
    
    school_name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    degree = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    field_of_study = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    start_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    end_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    description = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    grade = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )


class SkillItem(scrapy.Item):
    """Skill item."""
    
    skill_name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    endorsement_count = scrapy.Field(
        output_processor=TakeFirst()
    )


class CertificationItem(scrapy.Item):
    """Certification item."""
    
    name = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    issuing_organization = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    issue_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    expiration_date = scrapy.Field(
        output_processor=TakeFirst()
    )
    credential_id = scrapy.Field(
        input_processor=MapCompose(clean_text),
        output_processor=TakeFirst()
    )
    credential_url = scrapy.Field(
        output_processor=TakeFirst()
    )
