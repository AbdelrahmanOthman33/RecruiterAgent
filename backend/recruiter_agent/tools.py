from dataclasses import dataclass
from typing import Awaitable, Callable, Dict, List, Optional

from agents import RunContextWrapper, function_tool
from fastapi import WebSocket

from database.database import get_db
from database.crud import (
    create_applicant as crud_create_applicant,
    get_all_applicants as crud_get_all_applicants,
    get_applicant as crud_get_applicant,
    get_applicant_by_email as crud_get_applicant_by_email,
    update_applicant as crud_update_applicant,
    add_social as crud_add_social,
    get_applicant_socials as crud_get_applicant_socials,
    delete_social as crud_delete_social,
    create_job_application as crud_create_job_application,
    get_job_applications as crud_get_job_applications,
    get_applicant_applications as crud_get_applicant_applications,
    update_application_status as crud_update_application_status,
    get_job_by_description as crud_get_job_by_description,
)
@dataclass
class ToolContext:
    summarize: Callable[[str, str], Awaitable[str]]
    send_event: Callable[[str, str], Awaitable[None]]
    websocket: WebSocket
    job_id: str
    job_description: str
    trace_id: str
    user_id: str

@function_tool
async def create_new_applicant(
    wrapper: RunContextWrapper[ToolContext],
    email: str,
    first_name: str,
    last_name: str,
    resume_markdown: str,
    phone_number: Optional[str] = None,
):
    """
    Create an applicant from markdown resume data.
    """
    with get_db() as db:
        return crud_create_applicant(
            db,
            wrapper.context.user_id,
            email,
            first_name,
            last_name,
            resume_markdown,
            phone_number,
        )

@function_tool
async def list_all_applicants(wrapper: RunContextWrapper[ToolContext]):
    """
    Get all applicants in the database.
    """
    with get_db() as db:
        applicants = crud_get_all_applicants(db, wrapper.context.user_id)
        return [applicant.to_dict(include_applications=False) for applicant in applicants]

@function_tool
async def find_applicant_by_id(wrapper: RunContextWrapper[ToolContext], applicant_id: str):
    """
    Get an applicant by their ID.
    """
    with get_db() as db:
        applicant = crud_get_applicant(db, wrapper.context.user_id, applicant_id)
        return applicant.to_dict() if applicant else None

@function_tool
async def find_applicant_by_email(wrapper: RunContextWrapper[ToolContext], email: str):
    """
    Get an applicant by their email address.
    """
    with get_db() as db:
        applicant = crud_get_applicant_by_email(db, wrapper.context.user_id, email)
        return applicant.to_dict() if applicant else None

@function_tool
async def update_applicant_info(
    wrapper: RunContextWrapper[ToolContext],
    applicant_id: str,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    phone_number: Optional[str] = None,
    resume_markdown: Optional[str] = None,
):
    """
    Update an applicant's information by their ID.
    """
    with get_db() as db:
        update_data = {}
        if first_name is not None:
            update_data['first_name'] = first_name
        if last_name is not None:
            update_data['last_name'] = last_name
        if phone_number is not None:
            update_data['phone_number'] = phone_number
        if resume_markdown is not None:
            update_data['resume_markdown'] = resume_markdown

        applicant = crud_update_applicant(db, wrapper.context.user_id, applicant_id, **update_data)
        return applicant.to_dict() if applicant else None

@function_tool
async def add_social_media(
    wrapper: RunContextWrapper[ToolContext],
    applicant_id: str,
    platform: str,
    url: str,
):
    """
    Add a social media link to an applicant.
    Platform should be one of: linkedin, github, twitter, instagram, website
    """
    with get_db() as db:
        social = crud_add_social(db, wrapper.context.user_id, applicant_id, platform, url)
        return social.to_dict() if social else None

@function_tool
async def get_social_media(wrapper: RunContextWrapper[ToolContext], applicant_id: str):
    """
    Get all social media links for an applicant.
    """
    with get_db() as db:
        socials = crud_get_applicant_socials(db, wrapper.context.user_id, applicant_id)
        return [social.to_dict() for social in socials]

@function_tool
async def remove_social_media(wrapper: RunContextWrapper[ToolContext], social_id: str):
    """
    Delete a social media link by its ID.
    """
    with get_db() as db:
        return crud_delete_social(db, wrapper.context.user_id, social_id)

@function_tool
async def create_application(wrapper: RunContextWrapper[ToolContext], applicant_id: str, status: str = 'applied', notes: Optional[str] = None):
    """
    Create a job application for an applicant.
    Status should be one of: applied, reviewing, interviewed, rejected, hired
    """
    job_id = wrapper.context.job_id
    with get_db() as db:
        application = crud_create_job_application(
            db,
            wrapper.context.user_id,
            job_id,
            applicant_id,
            status,
            notes,
        )
        return application.to_dict() if application else None

@function_tool
async def get_applications_for_job(wrapper: RunContextWrapper[ToolContext]):
    """
    Get all job applications for a specific job.
    """
    job_id = wrapper.context.job_id
    with get_db() as db:
        applications = crud_get_job_applications(db, wrapper.context.user_id, job_id)
        return [app.to_dict() for app in applications]

@function_tool
async def get_applications_for_applicant(wrapper: RunContextWrapper[ToolContext], applicant_id: str):
    """
    Get all job applications for a specific applicant.
    """
    with get_db() as db:
        applications = crud_get_applicant_applications(db, wrapper.context.user_id, applicant_id)
        return [app.to_dict() for app in applications]

@function_tool
async def update_application_status_info(
    wrapper: RunContextWrapper[ToolContext],
    application_id: str,
    status: str,
    notes: Optional[str] = None,
):
    """
    Update the status of a job application.
    Status should be one of: applied, reviewing, interviewed, rejected, hired
    application_id: the id of the application to update
    """
    with get_db() as db:
        application = crud_update_application_status(
            db, wrapper.context.user_id, application_id, status, notes
        )
        return application.to_dict() if application else None

@function_tool
async def get_job_id_from_description(wrapper: RunContextWrapper[ToolContext], job_description: str):
    """
    Get the job ID for a given job description.
    """
    with get_db() as db:
        job = crud_get_job_by_description(db, wrapper.context.user_id, job_description)
        return job.job_id if job else None

def get_job_id(job_description: str, user_id: str):
    """
    Get the job ID for a given job description.
    """
    with get_db() as db:
        job = crud_get_job_by_description(db, user_id, job_description)
        return job.job_id if job else None
