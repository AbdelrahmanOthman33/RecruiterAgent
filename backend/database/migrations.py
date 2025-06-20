from sqlalchemy import text, inspect
from .database import engine, get_db
from .models import Base
import json
import logging
from log_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

def json_to_markdown(resume_data):
    """Convert JSON resume data to Markdown format."""
    if not resume_data:
        return ""
    
    # If it's a string, try to parse it as JSON
    if isinstance(resume_data, str):
        try:
            resume_data = json.loads(resume_data)
        except json.JSONDecodeError:
            return resume_data  # Return as-is if it's not valid JSON
    
    # If it's not a dict, return string representation
    if not isinstance(resume_data, dict):
        return str(resume_data)
    
    markdown = []
    
    # Personal Information
    if any(key in resume_data for key in ['name', 'email', 'phone', 'address', 'linkedin', 'github']):
        markdown.append("# Personal Information\n")
        if 'name' in resume_data:
            markdown.append(f"**Name:** {resume_data['name']}")
        if 'email' in resume_data:
            markdown.append(f"**Email:** {resume_data['email']}")
        if 'phone' in resume_data:
            markdown.append(f"**Phone:** {resume_data['phone']}")
        if 'address' in resume_data:
            markdown.append(f"**Address:** {resume_data['address']}")
        if 'linkedin' in resume_data:
            markdown.append(f"**LinkedIn:** {resume_data['linkedin']}")
        if 'github' in resume_data:
            markdown.append(f"**GitHub:** {resume_data['github']}")
        markdown.append("")
    
    # Summary/Objective
    if 'summary' in resume_data or 'objective' in resume_data:
        markdown.append("# Summary\n")
        summary = resume_data.get('summary') or resume_data.get('objective', '')
        markdown.append(f"{summary}\n")
    
    # Experience
    if 'experience' in resume_data and resume_data['experience']:
        markdown.append("# Experience\n")
        for exp in resume_data['experience']:
            if isinstance(exp, dict):
                title = exp.get('title', exp.get('position', ''))
                company = exp.get('company', '')
                duration = exp.get('duration', exp.get('dates', ''))
                description = exp.get('description', exp.get('responsibilities', ''))
                
                markdown.append(f"## {title}")
                if company:
                    markdown.append(f"**Company:** {company}")
                if duration:
                    markdown.append(f"**Duration:** {duration}")
                if description:
                    if isinstance(description, list):
                        markdown.append("**Responsibilities:**")
                        for item in description:
                            markdown.append(f"- {item}")
                    else:
                        markdown.append(f"**Description:** {description}")
                markdown.append("")
    
    # Education
    if 'education' in resume_data and resume_data['education']:
        markdown.append("# Education\n")
        for edu in resume_data['education']:
            if isinstance(edu, dict):
                degree = edu.get('degree', '')
                school = edu.get('school', edu.get('institution', ''))
                year = edu.get('year', edu.get('graduation', ''))
                gpa = edu.get('gpa', '')
                
                markdown.append(f"## {degree}")
                if school:
                    markdown.append(f"**Institution:** {school}")
                if year:
                    markdown.append(f"**Year:** {year}")
                if gpa:
                    markdown.append(f"**GPA:** {gpa}")
                markdown.append("")
    
    # Skills
    if 'skills' in resume_data and resume_data['skills']:
        markdown.append("# Skills\n")
        skills = resume_data['skills']
        if isinstance(skills, list):
            for skill in skills:
                markdown.append(f"- {skill}")
        elif isinstance(skills, dict):
            for category, skill_list in skills.items():
                markdown.append(f"## {category}")
                if isinstance(skill_list, list):
                    for skill in skill_list:
                        markdown.append(f"- {skill}")
                else:
                    markdown.append(f"- {skill_list}")
        else:
            markdown.append(f"{skills}")
        markdown.append("")
    
    # Projects
    if 'projects' in resume_data and resume_data['projects']:
        markdown.append("# Projects\n")
        for project in resume_data['projects']:
            if isinstance(project, dict):
                name = project.get('name', project.get('title', ''))
                description = project.get('description', '')
                technologies = project.get('technologies', project.get('tech_stack', ''))
                
                markdown.append(f"## {name}")
                if description:
                    markdown.append(f"**Description:** {description}")
                if technologies:
                    if isinstance(technologies, list):
                        markdown.append(f"**Technologies:** {', '.join(technologies)}")
                    else:
                        markdown.append(f"**Technologies:** {technologies}")
                markdown.append("")
    
    # Handle any other fields
    for key, value in resume_data.items():
        if key not in ['name', 'email', 'phone', 'address', 'linkedin', 'github', 
                      'summary', 'objective', 'experience', 'education', 'skills', 'projects']:
            markdown.append(f"# {key.title()}\n")
            if isinstance(value, list):
                for item in value:
                    markdown.append(f"- {item}")
            elif isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    markdown.append(f"**{sub_key}:** {sub_value}")
            else:
                markdown.append(f"{value}")
            markdown.append("")
    
    return "\n".join(markdown)

def run_migrations():
    """Run all database migrations."""
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    # Create all tables that don't exist
    Base.metadata.create_all(bind=engine)
    
    logger.info("Migration completed successfully")
    
    # Additional column migrations for existing tables
    with get_db() as db:
        # Migration 1: Add chat_name column to agents table (if not exists)
        try:
            columns = [col['name'] for col in inspector.get_columns('agents')]
            if 'chat_name' not in columns:
                db.execute(text("ALTER TABLE agents ADD COLUMN chat_name TEXT"))
                db.commit()
                logger.info("Migration 1: Added chat_name column to agents table")
        except Exception as e:
            db.rollback()
            pass

        # Migration 6: Add user_id column to major tables
        tables_and_columns = {
            'jobs': 'user_id TEXT REFERENCES users(user_id)',
            'agents': 'user_id TEXT REFERENCES users(user_id)',
            'applicants': 'user_id TEXT REFERENCES users(user_id)',
            'socials': 'user_id TEXT REFERENCES users(user_id)',
            'job_applications': 'user_id TEXT REFERENCES users(user_id)'
        }
        for table, column_def in tables_and_columns.items():
            try:
                columns = [col['name'] for col in inspector.get_columns(table)]
                if 'user_id' not in columns:
                    db.execute(text(f"ALTER TABLE {table} ADD COLUMN {column_def}"))
                    db.commit()
                    logger.info("Migration 6: Added user_id column to %s table", table)
            except Exception:
                db.rollback()
                pass

        # Migration 2: Add job_id column to agents table (if not exists)
        try:
            columns = [col['name'] for col in inspector.get_columns('agents')]
            if 'job_id' not in columns:
                db.execute(text("ALTER TABLE agents ADD COLUMN job_id TEXT REFERENCES jobs(job_id)"))
                db.commit()
                logger.info("Migration 2: Added job_id column to agents table")
        except Exception as e:
            db.rollback()
            pass

        # Create index on email for applicants (if table exists)
        try:
            if 'applicants' in inspector.get_table_names():
                db.execute(text("CREATE INDEX IF NOT EXISTS idx_applicants_email ON applicants(email)"))
                db.commit()
                logger.info("Migration 3: Created index on applicants email")
        except Exception as e:
            db.rollback()
            pass
        
        # Migration 4: Convert resume_json to resume_markdown
        try:
            if 'applicants' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('applicants')]
                if 'resume_json' in columns and 'resume_markdown' not in columns:
                    logger.info(
                        "Starting migration 4: Converting resume_json to resume_markdown..."
                    )
                    
                    # For SQLite, we need to create a new table and copy data
                    # First, backup related tables data
                    logger.info("Backing up related tables...")
                    socials_data = db.execute(text("SELECT * FROM socials")).fetchall()
                    job_applications_data = db.execute(text("SELECT * FROM job_applications")).fetchall()
                    
                    # Drop foreign key dependent tables
                    db.execute(text("DROP TABLE IF EXISTS socials"))
                    db.execute(text("DROP TABLE IF EXISTS job_applications"))
                    
                    # Create the new applicants table structure
                    logger.info("Creating new applicants table...")
                    db.execute(text("""
                        CREATE TABLE applicants_new (
                            applicant_id TEXT PRIMARY KEY,
                            email TEXT UNIQUE NOT NULL,
                            first_name TEXT NOT NULL,
                            last_name TEXT NOT NULL,
                            phone_number TEXT,
                            resume_markdown TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """))
                    
                    # Create index on email
                    db.execute(text("CREATE INDEX idx_applicants_new_email ON applicants_new(email)"))
                    
                    # Get all applicants with JSON resumes and convert them
                    logger.info("Converting resume data...")
                    result = db.execute(text("SELECT applicant_id, email, first_name, last_name, phone_number, resume_json, created_at, updated_at FROM applicants"))
                    applicants = result.fetchall()
                    
                    # Convert and insert each applicant
                    for applicant in applicants:
                        applicant_id, email, first_name, last_name, phone_number, resume_json, created_at, updated_at = applicant
                        try:
                            # Convert JSON to Markdown
                            resume_markdown = json_to_markdown(resume_json)
                            if not resume_markdown.strip():
                                resume_markdown = "# Resume\n\nNo resume data available."
                        except Exception as e:
                            logger.error(
                                "Error converting resume for applicant %s: %s",
                                applicant_id,
                                e,
                            )
                            resume_markdown = "# Resume\n\nResume data could not be converted from JSON format."
                        
                        # Insert into new table
                        db.execute(text("""
                            INSERT INTO applicants_new 
                            (applicant_id, email, first_name, last_name, phone_number, resume_markdown, created_at, updated_at)
                            VALUES (:applicant_id, :email, :first_name, :last_name, :phone_number, :resume_markdown, :created_at, :updated_at)
                        """), {
                            "applicant_id": applicant_id,
                            "email": email,
                            "first_name": first_name,
                            "last_name": last_name,
                            "phone_number": phone_number,
                            "resume_markdown": resume_markdown,
                            "created_at": created_at,
                            "updated_at": updated_at
                        })
                    
                    # Drop the old table and rename the new one
                    logger.info("Replacing applicants table...")
                    db.execute(text("DROP TABLE applicants"))
                    db.execute(text("ALTER TABLE applicants_new RENAME TO applicants"))
                    
                    # Recreate the dependent tables with proper foreign keys
                    logger.info("Recreating dependent tables...")
                    db.execute(text("""
                        CREATE TABLE socials (
                            social_id TEXT PRIMARY KEY,
                            applicant_id TEXT NOT NULL REFERENCES applicants(applicant_id),
                            platform TEXT NOT NULL,
                            url TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """))
                    
                    db.execute(text("""
                        CREATE TABLE job_applications (
                            application_id TEXT PRIMARY KEY,
                            job_id TEXT NOT NULL REFERENCES jobs(job_id),
                            applicant_id TEXT NOT NULL REFERENCES applicants(applicant_id),
                            status TEXT DEFAULT 'applied',
                            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            notes TEXT
                        )
                    """))
                    
                    # Restore data to dependent tables
                    logger.info("Restoring dependent tables data...")
                    for social in socials_data:
                        db.execute(text("""
                            INSERT INTO socials (social_id, applicant_id, platform, url, created_at)
                            VALUES (?, ?, ?, ?, ?)
                        """), social)
                    
                    for job_app in job_applications_data:
                        db.execute(text("""
                            INSERT INTO job_applications (application_id, job_id, applicant_id, status, applied_at, notes)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """), job_app)
                    
                    db.commit()
                    logger.info(
                        "Migration 4: Successfully converted resume_json to resume_markdown"
                    )
                    
        except Exception as e:
            db.rollback()
            logger.error("Migration 4 failed: %s", e)
            pass

        # Migration 5: Add application_stages column to jobs table (if not exists)
        try:
            columns = [col['name'] for col in inspector.get_columns('jobs')]
            if 'application_stages' not in columns:
                db.execute(text("ALTER TABLE jobs ADD COLUMN application_stages JSON"))
                db.commit()
                logger.info(
                    "Migration 5: Added application_stages column to jobs table"
                )
        except Exception as e:
            db.rollback()
            pass

        # Migration 7: Add fit_score and short_reason columns to job_applications table
        try:
            columns = [col['name'] for col in inspector.get_columns('job_applications')]
            if 'fit_score' not in columns:
                db.execute(text("ALTER TABLE job_applications ADD COLUMN fit_score INTEGER"))
                db.commit()
                logger.info(
                    "Migration 7: Added fit_score column to job_applications table"
                )
            if 'short_reason' not in columns:
                db.execute(text("ALTER TABLE job_applications ADD COLUMN short_reason TEXT"))
                db.commit()
                logger.info(
                    "Migration 7: Added short_reason column to job_applications table"
                )
        except Exception as e:
            db.rollback()
            pass

if __name__ == "__main__":
    run_migrations() 