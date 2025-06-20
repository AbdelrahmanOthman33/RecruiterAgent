#!/usr/bin/env python3
"""
Test script to verify JSON to Markdown conversion for resumes.
"""

from database.crud import json_to_markdown, create_applicant_from_json, create_applicant, get_applicant_by_email
from database.database import get_db
import json
import logging
from log_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

TEST_USER_ID = "test-user"

# Sample JSON resume data
sample_resume_json = {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-123-4567",
    "address": "123 Main St, Anytown, USA",
    "linkedin": "https://linkedin.com/in/johndoe",
    "github": "https://github.com/johndoe",
    "summary": "Experienced software engineer with 5+ years of full-stack development experience.",
    "experience": [
        {
            "title": "Senior Software Engineer",
            "company": "Tech Corp",
            "duration": "2020-2023",
            "responsibilities": [
                "Led development of microservices architecture",
                "Mentored junior developers",
                "Implemented CI/CD pipelines"
            ]
        },
        {
            "title": "Software Engineer",
            "company": "StartupXYZ",
            "duration": "2018-2020",
            "description": "Developed web applications using React and Node.js"
        }
    ],
    "education": [
        {
            "degree": "Bachelor of Science in Computer Science",
            "institution": "University of Technology",
            "year": "2018",
            "gpa": "3.8"
        }
    ],
    "skills": {
        "Programming Languages": ["Python", "JavaScript", "Java", "Go"],
        "Frameworks": ["React", "Node.js", "Django", "FastAPI"],
        "Databases": ["PostgreSQL", "MongoDB", "Redis"],
        "Tools": ["Docker", "Kubernetes", "AWS", "Git"]
    },
    "projects": [
        {
            "name": "E-commerce Platform",
            "description": "Built a scalable e-commerce platform using microservices",
            "technologies": ["Python", "React", "PostgreSQL", "Docker"]
        }
    ]
}

def test_json_to_markdown_conversion():
    """Test the JSON to Markdown conversion."""
    logger.info("Testing JSON to Markdown conversion...")
    logger.info("=" * 50)
    
    markdown = json_to_markdown(sample_resume_json)
    logger.info(markdown)
    logger.info("\n" + "=" * 50)
    logger.info("Conversion completed successfully!")
    return markdown

def test_database_operations():
    """Test database operations with Markdown resumes."""
    logger.info("\nTesting database operations...")
    logger.info("=" * 50)
    
    with get_db() as db:
        # Test creating applicant from JSON (with automatic conversion)
        logger.info("Creating applicant from JSON data...")
        applicant1 = create_applicant_from_json(
            db=db,
            user_id=TEST_USER_ID,
            email="john.doe.json@example.com",
            first_name="John",
            last_name="Doe (JSON)",
            resume_json=sample_resume_json,
            phone_number="+1-555-123-4567",
            socials=[
                {"platform": "linkedin", "url": "https://linkedin.com/in/johndoe"},
                {"platform": "github", "url": "https://github.com/johndoe"}
            ]
        )
        logger.info("Created applicant: %s", applicant1.applicant_id)
        
        # Test creating applicant with direct Markdown
        markdown_resume = json_to_markdown(sample_resume_json)
        logger.info("\nCreating applicant with Markdown data...")
        applicant2 = create_applicant(
            db=db,
            user_id=TEST_USER_ID,
            email="john.doe.markdown@example.com",
            first_name="John",
            last_name="Doe (Markdown)",
            resume_markdown=markdown_resume,
            phone_number="+1-555-123-4567"
        )
        logger.info("Created applicant: %s", applicant2.applicant_id)
        
        # Verify data retrieval
        logger.info("\nRetrieving applicants...")
        retrieved1 = get_applicant_by_email(db, TEST_USER_ID, "john.doe.json@example.com")
        retrieved2 = get_applicant_by_email(db, TEST_USER_ID, "john.doe.markdown@example.com")
        
        logger.info(
            "Retrieved applicant 1: %s %s",
            retrieved1.first_name,
            retrieved1.last_name,
        )
        logger.info(
            "Resume markdown length: %s characters",
            len(retrieved1.resume_markdown),
        )
        
        logger.info(
            "Retrieved applicant 2: %s %s",
            retrieved2.first_name,
            retrieved2.last_name,
        )
        logger.info(
            "Resume markdown length: %s characters",
            len(retrieved2.resume_markdown),
        )
        
        logger.info("\nFirst few lines of resume markdown:")
        logger.info(retrieved1.resume_markdown[:200] + "...")

if __name__ == "__main__":
    # Test conversion
    markdown = test_json_to_markdown_conversion()
    
    # Test database operations
    test_database_operations()
    
    logger.info("\n✅ All tests completed successfully!")
