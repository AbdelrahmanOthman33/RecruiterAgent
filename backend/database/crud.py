from sqlalchemy.orm import Session
from sqlalchemy import func
from .models import AgentState, Job, Applicant, Social, JobApplication, User
import json
from uuid import uuid4
from typing import List, Dict, Optional
from datetime import datetime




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

# ---------------------------------------------------------------------------
# User CRUD operations
# ---------------------------------------------------------------------------

def get_user(db: Session, user_id: str) -> Optional[User]:
    return db.query(User).filter(User.user_id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user_id: str, email: str, name: Optional[str] = None, picture: Optional[str] = None) -> User:
    user = User(user_id=user_id, email=email, name=name, picture=picture)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_or_create_user(db: Session, user_id: str, email: str, name: Optional[str] = None, picture: Optional[str] = None) -> User:
    user = get_user(db, user_id)
    if user:
        return user
    return create_user(db, user_id, email, name, picture)

# Job CRUD operations
def create_job(db: Session, user_id: str, job_title: str, job_description: str, application_stages: list | None = None):
    """Create a new job in the database."""
    job_id = str(uuid4())
    if application_stages is None:
        application_stages = ['applied', 'rejected', 'accepted']
    db_job = Job(
        job_id=job_id,
        job_title=job_title,
        job_description=job_description,
        application_stages=application_stages,
        user_id=user_id
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def get_all_jobs(db: Session, user_id: str, skip: int = 0, limit: int = 20, include_chat_count: bool = False):
    """Get jobs from the database with optional pagination."""
    query = db.query(Job).filter(Job.user_id == user_id)
    if include_chat_count:
        # Join once to aggregate chat counts per job
        query = query.outerjoin(AgentState, Job.job_id == AgentState.job_id)
        query = query.add_columns(func.count(AgentState.chat_id).label("chat_count"))
        query = query.group_by(Job.job_id)
    query = query.order_by(Job.created_at.desc())
    if skip:
        query = query.offset(skip)
    if limit:
        query = query.limit(limit)
    if include_chat_count:
        results = query.all()
        jobs = []
        for job, chat_count in results:
            data = job.to_dict()
            data["chat_count"] = chat_count
            jobs.append(data)
        return jobs
    else:
        return [job.to_dict() for job in query.all()]

def get_job(db: Session, user_id: str, job_id: str):
    """Get a specific job by ID."""
    return db.query(Job).filter(Job.job_id == job_id, Job.user_id == user_id).first()

def get_chat_counts(db: Session, user_id: str, job_ids: Optional[List[str]] = None) -> Dict[str, int]:
    """Return chat counts for the given job IDs in one query."""
    query = db.query(Job.job_id, func.count(AgentState.chat_id))\
        .outerjoin(AgentState, Job.job_id == AgentState.job_id)
    query = query.filter(Job.user_id == user_id)
    if job_ids:
        query = query.filter(Job.job_id.in_(job_ids))
    query = query.group_by(Job.job_id)
    results = query.all()
    return {job_id: count for job_id, count in results}

def get_job_with_chats(db: Session, user_id: str, job_id: str, skip: int = 0, limit: int = 20):
    """Get a job with its associated chats using pagination."""
    job = db.query(Job).filter(Job.job_id == job_id, Job.user_id == user_id).first()
    if job:
        query = db.query(AgentState).filter(AgentState.job_id == job_id, AgentState.user_id == user_id).order_by(
            AgentState.chat_id.desc()
        )
        if skip:
            query = query.offset(skip)
        if limit:
            query = query.limit(limit)
        chats = query.all()
        result = job.to_dict()
        result['chats'] = [chat.to_dict() for chat in chats]
        return result
    return None

def update_job(db: Session, user_id: str, job_id: str, job_title: str = None, job_description: str = None,
               application_stages: list | None = None):
    """Update a job's details."""
    db_job = db.query(Job).filter(Job.job_id == job_id, Job.user_id == user_id).first()
    if db_job:
        if job_title is not None:
            db_job.job_title = job_title
        if job_description is not None:
            db_job.job_description = job_description
        if application_stages is not None:
            db_job.application_stages = application_stages
        db.commit()
        db.refresh(db_job)
    return db_job

def delete_job(db: Session, user_id: str, job_id: str):
    """Delete a job and all its associated chats."""
    # First delete all associated chats
    db.query(AgentState).filter(AgentState.job_id == job_id, AgentState.user_id == user_id).delete()
    # Then delete the job
    db_job = db.query(Job).filter(Job.job_id == job_id, Job.user_id == user_id).first()
    if db_job:
        db.delete(db_job)
        db.commit()
        return True
    return False

# Agent State CRUD operations (updated)
def save_agent_state(db: Session, chat_id: str, state: dict):
    """Save or update agent state in the database."""
    db_state = db.query(AgentState).filter(AgentState.chat_id == chat_id).first()
    
    # Ensure lists are JSON encoded
    state_data = {
        'trace_id': state['trace_id'],
        'conversation_history': json.dumps(state['conversation_history']),
        'job_description': state['job_description'],
        'messages': json.dumps(state.get('messages', [])),
        'chat_name': state.get('chat_name'),
        'job_id': state.get('job_id'),
        'user_id': state.get('user_id')
    }
    
    if db_state:
        # Update existing state
        db_state.trace_id = state_data['trace_id']
        db_state.conversation_history = state_data['conversation_history']
        db_state.job_description = state_data['job_description']
        db_state.messages = state_data['messages']
        db_state.chat_name = state_data['chat_name']
        db_state.job_id = state_data['job_id']
        if state_data['user_id']:
            db_state.user_id = state_data['user_id']
    else:
        # Create new state
        db_state = AgentState.from_dict({
            'chat_id': chat_id,
            **state_data
        })
        db.add(db_state)
    db.commit()
    return db_state

def get_agent_state(db: Session, chat_id: str):
    """Get agent state from the database."""
    db_state = db.query(AgentState).filter(AgentState.chat_id == chat_id).first()
    return db_state.to_dict() if db_state else None

def get_chats_by_job(db: Session, job_id: str, skip: int = 0, limit: int = 20):
    """Get chats for a specific job with optional pagination."""
    query = db.query(AgentState).filter(AgentState.job_id == job_id).order_by(
        AgentState.chat_id.desc()
    )
    if skip:
        query = query.offset(skip)
    if limit:
        query = query.limit(limit)
    chats = query.all()
    return [chat.to_dict() for chat in chats]

def delete_agent_state(db: Session, chat_id: str):
    """Delete agent state from the database."""
    db_state = db.query(AgentState).filter(AgentState.chat_id == chat_id).first()
    if db_state:
        db.delete(db_state)
        db.commit()
        return True
    return False

# Applicant CRUD operations
def create_applicant_from_json(db: Session, user_id: str, email: str, first_name: str, last_name: str,
                               resume_json: dict, phone_number: str = None, socials: List[Dict] = None):
    """Create an applicant from JSON resume data (backward compatibility)."""
    resume_markdown = json_to_markdown(resume_json)
    return create_applicant(db, user_id, email, first_name, last_name, resume_markdown, phone_number, socials)

def create_applicant(db: Session, user_id: str, email: str, first_name: str, last_name: str,
                    resume_markdown: str, phone_number: str = None, socials: List[Dict] = None):
    """Create a new applicant or update existing one if email already exists."""
    # Check if applicant with this email already exists
    existing_applicant = db.query(Applicant).filter(Applicant.email == email).first()
    
    if existing_applicant:
        # Update existing applicant
        if not existing_applicant.user_id:
            existing_applicant.user_id = user_id
        existing_applicant.first_name = first_name
        existing_applicant.last_name = last_name
        existing_applicant.phone_number = phone_number
        existing_applicant.resume_markdown = resume_markdown
        existing_applicant.updated_at = datetime.utcnow()
        
        # Remove existing socials and add new ones
        db.query(Social).filter(Social.applicant_id == existing_applicant.applicant_id).delete()
        
        if socials:
            for social_data in socials:
                social = Social(
                    social_id=str(uuid4()),
                    applicant_id=existing_applicant.applicant_id,
                    user_id=user_id,
                    platform=social_data['platform'],
                    url=social_data['url']
                )
                db.add(social)
        
        db.commit()
        db.refresh(existing_applicant)
        return existing_applicant
    else:
        # Create new applicant
        applicant_id = str(uuid4())
        db_applicant = Applicant(
            applicant_id=applicant_id,
            user_id=user_id,
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            resume_markdown=resume_markdown
        )
        db.add(db_applicant)
        
        # Add socials if provided
        if socials:
            for social_data in socials:
                social = Social(
                    social_id=str(uuid4()),
                    applicant_id=applicant_id,
                    user_id=user_id,
                    platform=social_data['platform'],
                    url=social_data['url']
                )
                db.add(social)
        
        db.commit()
        db.refresh(db_applicant)
        return db_applicant

def get_all_applicants(db: Session, user_id: str, skip: int = 0, limit: int = 20, search: Optional[str] = None):
    """Get applicants from the database with optional pagination and name search."""
    query = db.query(Applicant).filter(Applicant.user_id == user_id)
    if search:
        like = f"%{search}%"
        query = query.filter((Applicant.first_name.ilike(like)) | (Applicant.last_name.ilike(like)))
    query = query.order_by(Applicant.created_at.desc())
    if skip:
        query = query.offset(skip)
    if limit:
        query = query.limit(limit)
    applicants = query.all()
    return applicants

def get_applicant(db: Session, user_id: str, applicant_id: str):
    """Get a specific applicant by ID."""
    return db.query(Applicant).filter(Applicant.applicant_id == applicant_id, Applicant.user_id == user_id).first()

def get_applicant_by_email(db: Session, user_id: str, email: str):
    """Get a specific applicant by email."""
    return db.query(Applicant).filter(Applicant.email == email, Applicant.user_id == user_id).first()

def update_applicant(db: Session, user_id: str, applicant_id: str, **kwargs):
    """Update an applicant's details."""
    db_applicant = db.query(Applicant).filter(Applicant.applicant_id == applicant_id, Applicant.user_id == user_id).first()
    if db_applicant:
        for key, value in kwargs.items():
            if hasattr(db_applicant, key) and value is not None:
                setattr(db_applicant, key, value)
        db_applicant.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_applicant)
    return db_applicant

def delete_applicant(db: Session, user_id: str, applicant_id: str):
    """Delete an applicant and all associated data."""
    db_applicant = db.query(Applicant).filter(Applicant.applicant_id == applicant_id, Applicant.user_id == user_id).first()
    if db_applicant:
        db.delete(db_applicant)
        db.commit()
        return True
    return False

# Social CRUD operations
def add_social(db: Session, user_id: str, applicant_id: str, platform: str, url: str):
    """Add a social media link for an applicant."""
    # Check if this social link already exists for the applicant
    existing_social = db.query(Social).filter(
        Social.applicant_id == applicant_id,
        Social.platform == platform,
        Social.url == url
    ).first()
    if existing_social:
        return existing_social
    
    social = Social(
        social_id=str(uuid4()),
        applicant_id=applicant_id,
        user_id=user_id,
        platform=platform,
        url=url
    )
    db.add(social)
    db.commit()
    db.refresh(social)
    return social

def get_applicant_socials(db: Session, user_id: str, applicant_id: str):
    """Get all social media links for an applicant."""
    return db.query(Social).filter(Social.applicant_id == applicant_id, Social.user_id == user_id).all()

def delete_social(db: Session, user_id: str, social_id: str):
    """Delete a social media link."""
    social = db.query(Social).filter(Social.social_id == social_id, Social.user_id == user_id).first()
    if social:
        db.delete(social)
        db.commit()
        return True
    return False

# Job Application CRUD operations
def create_job_application(db: Session, user_id: str, job_id: str, applicant_id: str,
                           status: str = 'applied', notes: str = None,
                           fit_score: int = None, short_reason: str = None):
    """Create a new job application."""
    # Check if application already exists
    existing_application = db.query(JobApplication).filter(
        JobApplication.job_id == job_id,
        JobApplication.applicant_id == applicant_id
    ).first()
    
    if existing_application:
        # Update existing application
        existing_application.status = status
        existing_application.notes = notes
        existing_application.applied_at = datetime.utcnow()
        if fit_score is not None:
            existing_application.fit_score = fit_score
        if short_reason is not None:
            existing_application.short_reason = short_reason
        db.commit()
        db.refresh(existing_application)
        return existing_application
    else:
        # Create new application
        application = JobApplication(
            application_id=str(uuid4()),
            job_id=job_id,
            applicant_id=applicant_id,
            user_id=user_id,
            status=status,
            notes=notes,
            fit_score=fit_score,
            short_reason=short_reason
        )
        db.add(application)
        db.commit()
        db.refresh(application)
        return application

def assign_applicant_to_job(db: Session, job_id: str, email: str,
                            status: str = 'applied', notes: str = None,
                            fit_score: int = None, short_reason: str = None):
    """Assign an applicant to a job by email address."""
    # Find applicant by email
    applicant = get_applicant_by_email(db, email)
    if not applicant:
        # If applicant does not exist, we cannot proceed.
        # The caller should handle this case (e.g., by creating the applicant first).
        return None, f"Applicant with email {email} not found."

    # Create or update application
    application = create_job_application(
        db, user_id, job_id, applicant.applicant_id, status, notes, fit_score, short_reason
    )
    return application, None

def bulk_assign_applicants(db: Session, user_id: str, job_id: str, emails: List[str], status: str = 'applied', notes: str = None) -> List[JobApplication]:
    """Assign multiple applicants to a job in one query."""
    if not emails:
        return []
    applicants = db.query(Applicant).filter(Applicant.email.in_(emails)).all()
    job = get_job(db, job_id)
    if not job:
        return []
    email_to_applicant = {a.email: a for a in applicants}
    applications = []
    for email in emails:
        applicant = email_to_applicant.get(email)
        if not applicant:
            continue
        application = create_job_application(db, user_id, job_id, applicant.applicant_id, status, notes)
        applications.append(application)
    return applications

def get_job_applications(db: Session, user_id: str, job_id: str, status: Optional[str] = None, skip: int = 0, limit: int = 20):
    """Get applications for a job with optional pagination."""
    query = db.query(JobApplication).filter(JobApplication.job_id == job_id, JobApplication.user_id == user_id)

    if status:
        query = query.filter(JobApplication.status == status)
    
    query = query.order_by(JobApplication.fit_score.desc().nulls_last(), JobApplication.applied_at.desc())

    if skip:
        query = query.offset(skip)
    if limit:
        query = query.limit(limit)
    return [app.to_dict() for app in query.all()]

def get_applicant_applications(db: Session, user_id: str, applicant_id: str, skip: int = 0, limit: int = 20):
    """Get applications for an applicant with optional pagination."""
    query = db.query(JobApplication).filter(JobApplication.applicant_id == applicant_id, JobApplication.user_id == user_id)
    if skip:
        query = query.offset(skip)
    if limit:
        query = query.limit(limit)
    return query.all()

def update_application_status(db: Session, user_id: str, application_id: str, status: str, notes: str = None):
    """Update the status of a job application."""
    application = db.query(JobApplication).filter(JobApplication.application_id == application_id, JobApplication.user_id == user_id).first()
    if application:
        application.status = status
        if notes is not None:
            application.notes = notes
        db.commit()
        db.refresh(application)
        return application
    return None

def delete_job_application(db: Session, user_id: str, application_id: str):
    """Delete a job application."""
    db_application = db.query(JobApplication).filter(JobApplication.application_id == application_id, JobApplication.user_id == user_id).first()
    if db_application:
        db.delete(db_application)
        db.commit()
        return True
    return False

def get_job_by_description(db: Session, user_id: str, job_description: str):
    """Get a job by its description."""
    return db.query(Job).filter(Job.job_description == job_description, Job.user_id == user_id).first()
