from sqlalchemy import Column, String, Text, create_engine, ForeignKey, DateTime, JSON, Table, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import json
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    user_id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=True)
    picture = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    jobs = relationship("Job", back_populates="user", cascade="all, delete-orphan")
    agents = relationship("AgentState", back_populates="user", cascade="all, delete-orphan")
    applicants = relationship("Applicant", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'email': self.email,
            'name': self.name,
            'picture': self.picture,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Job(Base):
    __tablename__ = 'jobs'

    job_id = Column(String, primary_key=True)
    job_title = Column(String, nullable=False)
    job_description = Column(Text, nullable=False)
    application_stages = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False)

    user = relationship("User", back_populates="jobs")
    
    # Relationship to chats
    chats = relationship("AgentState", back_populates="job")
    job_applications = relationship("JobApplication", back_populates="job", cascade="all, delete-orphan")

    def to_dict(self):
        """Convert the database record to a dictionary."""
        return {
            'job_id': self.job_id,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'application_stages': self.application_stages,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user_id': self.user_id
        }

class AgentState(Base):
    __tablename__ = 'agents'

    chat_id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey('jobs.job_id'), nullable=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False)
    trace_id = Column(String, nullable=False)
    conversation_history = Column(Text, nullable=False)
    job_description = Column(Text, nullable=True)  # Keep for backward compatibility
    messages = Column(Text, nullable=False, default='[]')  # Store all UI messages as JSON array
    chat_name = Column(String, nullable=True)  # Store the chat name

    # Relationship to job
    job = relationship("Job", back_populates="chats")
    user = relationship("User", back_populates="agents")

    def to_dict(self):
        """Convert the database record to a dictionary with proper JSON decoding."""
        try:
            conversation_history = json.loads(self.conversation_history)
        except (json.JSONDecodeError, TypeError):
            conversation_history = []
            
        try:
            messages = json.loads(self.messages)
        except (json.JSONDecodeError, TypeError):
            messages = []
            
        return {
            'chat_id': self.chat_id,
            'job_id': self.job_id,
            'trace_id': self.trace_id,
            'conversation_history': conversation_history,
            'job_description': self.job_description if self.job_description else (self.job.job_description if self.job else None),
            'messages': messages,
            'chat_name': self.chat_name,
            'job': self.job.to_dict() if self.job else None,
            'user_id': self.user_id
        }

    @classmethod
    def from_dict(cls, data):
        """Create a database record from a dictionary with proper JSON encoding."""
        return cls(
            chat_id=data['chat_id'],
            job_id=data.get('job_id'),
            user_id=data.get('user_id'),
            trace_id=data['trace_id'],
            conversation_history=json.dumps(data.get('conversation_history', [])),
            job_description=data.get('job_description'),
            messages=json.dumps(data.get('messages', [])),
            chat_name=data.get('chat_name')
        )

class Applicant(Base):
    __tablename__ = 'applicants'

    applicant_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    resume_markdown = Column(Text, nullable=False)  # Store resume as Markdown
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    socials = relationship("Social", back_populates="applicant", cascade="all, delete-orphan")
    job_applications = relationship("JobApplication", back_populates="applicant", cascade="all, delete-orphan")
    user = relationship("User", back_populates="applicants")

    def to_dict(self, include_applications=True):
        """Convert the database record to a dictionary."""
        result = {
            'applicant_id': self.applicant_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone_number': self.phone_number,
            'resume_markdown': self.resume_markdown,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'socials': [social.to_dict() for social in self.socials] if self.socials else [],
            'user_id': self.user_id
        }
        
        if include_applications:
            result['applications'] = [app.to_dict(include_applicant=False) for app in self.job_applications] if self.job_applications else []
        
        return result

class Social(Base):
    __tablename__ = 'socials'

    social_id = Column(String, primary_key=True)
    applicant_id = Column(String, ForeignKey('applicants.applicant_id'), nullable=False)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False)
    platform = Column(String, nullable=False)  # 'twitter', 'instagram', 'linkedin', 'github', 'website'
    url = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    applicant = relationship("Applicant", back_populates="socials")
    user = relationship("User")

    def to_dict(self):
        """Convert the database record to a dictionary."""
        return {
            'social_id': self.social_id,
            'applicant_id': self.applicant_id,
            'platform': self.platform,
            'url': self.url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user_id': self.user_id
        }

class JobApplication(Base):
    __tablename__ = 'job_applications'

    application_id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey('jobs.job_id'), nullable=False)
    applicant_id = Column(String, ForeignKey('applicants.applicant_id'), nullable=False)
    user_id = Column(String, ForeignKey('users.user_id'), nullable=False)
    status = Column(String, default='applied')  # 'applied', 'reviewing', 'interviewed', 'rejected', 'hired'
    applied_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)
    fit_score = Column(Integer, nullable=True)
    short_reason = Column(Text, nullable=True)
    
    # Relationships
    job = relationship("Job", back_populates="job_applications")
    applicant = relationship("Applicant", back_populates="job_applications")
    user = relationship("User")

    def to_dict(self, include_applicant=True):
        """Convert the database record to a dictionary."""
        result = {
            'application_id': self.application_id,
            'job_id': self.job_id,
            'applicant_id': self.applicant_id,
            'status': self.status,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None,
            'notes': self.notes,
            'fit_score': self.fit_score,
            'short_reason': self.short_reason,
            'job': self.job.to_dict() if self.job else None,
            'user_id': self.user_id
        }
        
        if include_applicant:
            result['applicant'] = self.applicant.to_dict(include_applications=False) if self.applicant else None
        
        return result 