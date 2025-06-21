import uuid
import logging
import traceback
import sys
import os

# Ensure local modules are imported first (avoid conflicts with system packages)
sys.path.insert(0, os.path.dirname(__file__))
from log_config import configure_logging

# Configure logging and get log file path
log_file = configure_logging()
logger = logging.getLogger(__name__)

# Log startup information
logger.info("🚀 Starting RecruiterAgent backend...")
logger.info(f"📍 Working directory: {os.getcwd()}")
logger.info(f"🐍 Python version: {os.sys.version}")
logger.info(f"📝 Log file: {log_file}")
logger.debug("Debug logging is enabled - you'll see detailed logs")
from fastapi import Depends, FastAPI, WebSocket, HTTPException, UploadFile, File, WebSocketDisconnect, Response, Request
from sse_starlette import EventSourceResponse
from fastapi.middleware.cors import CORSMiddleware
from middleware.cache_headers import CacheHeadersMiddleware
from pydantic import BaseModel
import json
import asyncio
import os
import shutil
from recruiter_agent.agent import RecruiterAgent as GitHubAgent
from typing import Dict, List, Optional
from database.database import init_db, get_db
from database.crud import (
    save_agent_state, get_agent_state, create_job, get_all_jobs,
    get_job, get_job_with_chats, update_job, delete_job, get_chats_by_job,
    create_applicant, get_all_applicants, get_applicant, get_applicant_by_email,
    update_applicant, delete_applicant, add_social, get_applicant_socials,
    delete_social, create_job_application, assign_applicant_to_job,
    get_job_applications, get_applicant_applications, update_application_status,
    delete_job_application, bulk_assign_applicants, get_chat_counts,
    get_or_create_user
)
from auth import get_current_user
from sqlalchemy.orm import Session
from database.models import AgentState
from database.migrations import run_migrations
from parsing_agent import parse_and_register_applicant
from fit_scan_agent import is_potential_fit
import s3_utils
from weakref import WeakSet
import datetime
from context_utils import build_applicant_context, merge_title_description
from usage_limits import (
    enforce_applicant_limit,
    enforce_job_limit,
    enforce_chat_limit,
    is_limited,
    MAX_MESSAGES_PER_CHAT,
    CONTACT_EMAIL,
    USAGE_LIMIT_MESSAGE,
)

app = FastAPI(root_path=os.getenv("API_ROOT_PATH", ""))

# Configure CORS
allowed_origins = [origin.strip() for origin in os.getenv("ALLOWED_ORIGINS", "*").split(',')]
logger.info(f"🌐 CORS allowed origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add conditional caching headers for JSON responses
app.add_middleware(CacheHeadersMiddleware)

# Pydantic models for request bodies
class JobCreate(BaseModel):
    job_title: str
    job_description: str
    application_stages: Optional[List[str]] = None

class JobUpdate(BaseModel):
    job_title: Optional[str] = None
    job_description: Optional[str] = None
    application_stages: Optional[List[str]] = None

class SocialCreate(BaseModel):
    platform: str  # 'twitter', 'instagram', 'linkedin', 'github', 'website'
    url: str

class ApplicantCreate(BaseModel):
    email: str
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    resume_markdown: str
    socials: Optional[List[SocialCreate]] = None

class ApplicantUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone_number: Optional[str] = None
    resume_markdown: Optional[str] = None

class JobApplicationCreate(BaseModel):
    job_id: str
    applicant_id: str
    status: Optional[str] = 'applied'
    notes: Optional[str] = None
    fit_score: Optional[int] = None
    short_reason: Optional[str] = None

class AssignApplicantToJob(BaseModel):
    job_id: str
    email: str
    status: Optional[str] = 'applied'
    notes: Optional[str] = None
    fit_score: Optional[int] = None
    short_reason: Optional[str] = None

class BulkAssign(BaseModel):
    job_id: str
    emails: List[str]
    status: Optional[str] = 'applied'
    notes: Optional[str] = None

class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None

# Initialize database and run migrations
init_db()
run_migrations()

# Store active agents by chat ID
chat_agents: Dict[str, GitHubAgent] = {}

# Store background tasks to prevent them from being garbage collected
background_tasks: WeakSet = WeakSet()

# Track active processing tasks per chat
chat_tasks: Dict[str, asyncio.Task] = {}

# Maximum number of concurrent LLM requests when scanning applicants
SCAN_DB_CONCURRENCY = int(os.getenv("SCAN_DB_CONCURRENCY", "5"))

async def save_agent_state_periodically(chat_id: str, agent: GitHubAgent):
    """Periodically save agent state while it's processing in background."""
    while not agent.is_background_mode or chat_id in chat_agents:
        try:
            agent_state = agent.get_state()
            agent_state['job_id'] = getattr(agent, '_job_id', None)
            agent_state['user_id'] = getattr(agent, '_user_id', None)
            with get_db() as db:
                save_agent_state(db, chat_id, agent_state)
            await asyncio.sleep(10)  # Save every 10 seconds
        except Exception as e:
            logger.error("Error saving agent state for %s: %s", chat_id, str(e))
            await asyncio.sleep(10)

async def continue_agent_processing(chat_id: str, task: asyncio.Task, agent: GitHubAgent):
    """Monitor ongoing processing after websocket detaches without re-invoking chat."""
    try:
        logger.info("Continuing background processing for chat %s", chat_id)

        # Start periodic state saving
        save_task = asyncio.create_task(save_agent_state_periodically(chat_id, agent))
        background_tasks.add(save_task)

        # Wait for the original chat task to finish
        if task:
            await task

        # Final state save
        agent_state = agent.get_state()
        agent_state['job_id'] = getattr(agent, '_job_id', None)
        agent_state['user_id'] = getattr(agent, '_user_id', None)
        with get_db() as db:
            save_agent_state(db, chat_id, agent_state)

        logger.info("Background processing completed for chat %s", chat_id)

    except Exception as e:
        logger.error("Error in background processing for %s: %s", chat_id, str(e))
        logger.error("Error traceback: %s", traceback.format_exc())
        logger.debug("Error details - Type: %s, Args: %s", type(e).__name__, e.args)
        
        # Log agent state for debugging
        try:
            logger.debug("Agent state keys: %s", list(agent.get_state().keys()) if hasattr(agent, 'get_state') else 'No get_state method')
            if hasattr(agent, 'messages') and agent.messages:
                logger.debug("Last agent message: %s", agent.messages[-1] if agent.messages else 'No messages')
        except Exception as debug_error:
            logger.error("Error getting debug info: %s", str(debug_error))
        
        # Save state even if there was an error
        try:
            agent_state = agent.get_state()
            agent_state['job_id'] = getattr(agent, '_job_id', None)
            agent_state['user_id'] = getattr(agent, '_user_id', None)
            with get_db() as db:
                save_agent_state(db, chat_id, agent_state)
        except Exception as save_error:
            logger.error("Error saving state after error: %s", str(save_error))
            logger.error("Save error traceback: %s", traceback.format_exc())
    finally:
        # Cancel the periodic save task
        save_task.cancel()
        try:
            await save_task
        except asyncio.CancelledError:
            pass

# Job endpoints
@app.post("/jobs")
def create_new_job(job: JobCreate, user=Depends(get_current_user)):
    """Create a new job."""
    with get_db() as db:
        enforce_job_limit(db, user)
        db_job = create_job(db, user.user_id, job.job_title, job.job_description, job.application_stages)
        return db_job.to_dict()

@app.get("/jobs")
def get_jobs(skip: int = 0, limit: int = 20, include_chat_count: int = 0, user=Depends(get_current_user)):
    """Get jobs with pagination."""
    with get_db() as db:
        jobs = get_all_jobs(db, user.user_id, skip=skip, limit=limit, include_chat_count=bool(include_chat_count))
        return jobs

@app.get("/jobs/chat-counts")
def get_jobs_chat_counts(ids: Optional[str] = None, user=Depends(get_current_user)):
    job_ids = ids.split(",") if ids else None
    with get_db() as db:
        return get_chat_counts(db, user.user_id, job_ids)

@app.get("/jobs/{job_id}")
def get_job_details(job_id: str, response: Response, user=Depends(get_current_user)):
    """Get a specific job by ID."""
    with get_db() as db:
        job = get_job(db, user.user_id, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        data = job.to_dict()
        if job.created_at:
            response.headers["Last-Modified"] = job.created_at.strftime("%a, %d %b %Y %H:%M:%S GMT")
        response.headers["ETag"] = job.job_id
        return data

@app.get("/jobs/{job_id}/chats")
def get_job_chats(job_id: str, skip: int = 0, limit: int = 20, user=Depends(get_current_user)):
    """Get chats for a specific job with pagination."""
    with get_db() as db:
        job = get_job(db, user.user_id, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return get_job_with_chats(db, user.user_id, job_id, skip=skip, limit=limit)

@app.put("/jobs/{job_id}")
def update_job_details(job_id: str, job: JobUpdate, user=Depends(get_current_user)):
    """Update a job's details."""
    with get_db() as db:
        db_job = update_job(db, user.user_id, job_id, job.job_title, job.job_description, job.application_stages)
        if not db_job:
            raise HTTPException(status_code=404, detail="Job not found")
        return db_job.to_dict()

@app.delete("/jobs/{job_id}")
def delete_job_and_chats(job_id: str, user=Depends(get_current_user)):
    """Delete a job and all its associated chats."""
    with get_db() as db:
        if delete_job(db, user.user_id, job_id):
            return {"message": "Job deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Job not found")

@app.get("/chats")
def get_all_chats(skip: int = 0, limit: int = 20, user=Depends(get_current_user)):
    """Get chats from the database with pagination."""
    with get_db() as db:
        query = db.query(AgentState).filter(AgentState.user_id == user.user_id).order_by(AgentState.chat_id.desc())
        if skip:
            query = query.offset(skip)
        if limit:
            query = query.limit(limit)
        chats = query.all()
        return [chat.to_dict() for chat in chats]

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    logger.debug("🔌 WebSocket connection attempt - Headers: %s", dict(websocket.headers))
    logger.debug("🔌 WebSocket query params: %s", dict(websocket.query_params))
    
    token = websocket.headers.get("sec-websocket-protocol")
    if not token:
        token = websocket.query_params.get("token")
    if not token:
        logger.error("❌ WebSocket connection rejected - No token provided")
        await websocket.close(code=4001)
        return
    
    logger.debug("🔑 WebSocket token found: %s...", token[:20] if len(token) > 20 else token)
    try:
        # Manually create a DB session when calling the dependency outside
        # of FastAPI's request context
        with get_db() as db:
            user = await get_current_user(
                Request({'type': 'http', 'headers': [(b'authorization', f'Bearer {token}'.encode())]}),
                db=db,
            )
            user_id = user.user_id  # capture early before the session closes
    except HTTPException:
        await websocket.close(code=4001)
        return
    await websocket.accept(subprotocol=token)
    current_chat_id = None
    try:
        while True:
            try:
                # This will raise WebSocketDisconnect when client disconnects
                data = await websocket.receive_text()
                message_data = json.loads(data)
                chat_id = message_data.get("chat_id")
                job_id = message_data.get("job_id")
                applicant_ids = message_data.get("applicant_ids", [])
                current_chat_id = chat_id
                
                if not chat_id:
                    await websocket.send_json({
                        "type": "message",
                        "content": "Error: No chat ID provided"
                    })
                    continue

                # Get or create agent for this chat ID
                if chat_id not in chat_agents:
                    # Try to load from database first
                    with get_db() as db:
                        state = get_agent_state(db, chat_id)

                    if state:
                        # Get job description from associated job, merging title
                        job_description = state['job_description']
                        if state.get('job_id'):
                            with get_db() as db:
                                job = get_job(db, user_id, state['job_id'])
                                if job:
                                    job_description = merge_title_description(
                                        job.job_title, job.job_description
                                    )

                        agent = GitHubAgent.load_from_memory(
                            trace_id=state['trace_id'],
                            conversation_history=state['conversation_history'],
                            job_description=job_description,
                            websocket=websocket,
                            messages=state.get('messages', []),
                            chat_name=state.get('chat_name'),
                            user_id=user_id,
                        )
                        # Store job_id with agent
                        agent._job_id = state.get('job_id') or job_id
                        agent._user_id = user_id
                    else:
                        print(f"Creating new agent for chat {chat_id}")
                        print(f"Job ID: {job_id}")
                        if job_id:
                            with get_db() as db:
                                print(f"Enforcing chat limit for job {job_id}")
                                enforce_chat_limit(db, user, job_id)
                        # Create new agent - get job description from job_id if provided
                        job_description = message_data.get("job_description", "")
                        if job_id:
                            with get_db() as db:
                                job = get_job(db, user_id, job_id)
                                if job:
                                    job_description = merge_title_description(
                                        job.job_title, job.job_description
                                    )
                        
                        agent = GitHubAgent(
                            job_description=job_description,
                            websocket=websocket,
                            user_id=user_id,
                        )
                        # Store job_id with agent
                        agent._job_id = job_id
                        agent._user_id = user_id
                    chat_agents[chat_id] = agent
                else:
                    # Update the websocket for existing agent (reconnection case)
                    chat_agents[chat_id].websocket = websocket
                    # Update job_id if provided
                    if job_id:
                        chat_agents[chat_id]._job_id = job_id

                if is_limited(user) and len(chat_agents[chat_id].messages) >= MAX_MESSAGES_PER_CHAT:
                    await websocket.send_json({
                        "type": "error",
                        "content": USAGE_LIMIT_MESSAGE,
                    })
                    continue
                
                # Process the message using the existing agent with applicant context
                user_message = message_data.get("message", "")
                
                # If applicant_ids are provided, fetch applicant data and add context
                applicant_context = ""
                applicants = []  # store simple dicts for mention processing
                if applicant_ids:
                    with get_db() as db:
                        db_applicants = []
                        for applicant_id in applicant_ids:
                            applicant = get_applicant(db, user_id, applicant_id)
                            if applicant:
                                db_applicants.append(applicant)
                                applicants.append({
                                    "applicant_id": applicant.applicant_id,
                                    "first_name": applicant.first_name,
                                    "last_name": applicant.last_name,
                                })

                        if db_applicants:
                            applicant_context = build_applicant_context(db_applicants)
                
                # Combine the user message with applicant context
                enhanced_message = user_message + applicant_context
                
                # Process the message - run chat and monitor errors
                try:
                    processing_task = asyncio.create_task(
                        chat_agents[chat_id].chat(enhanced_message)
                    )
                    chat_tasks[chat_id] = processing_task
                    await processing_task

                    # Replace stored message with user content and mention markup for UI
                    if chat_agents[chat_id].messages:
                        processed_message = user_message
                        if applicants:
                            for applicant in applicants:
                                full_name = f"@{applicant['first_name']} {applicant['last_name']}"
                                applicant_id = applicant['applicant_id']
                                processed_message = processed_message.replace(
                                    full_name,
                                    f'<span class="mention" data-id="{applicant_id}">{full_name}</span>'
                                )

                        chat_agents[chat_id].messages[-1]["content"] = processed_message
                        if applicant_ids:
                            chat_agents[chat_id].messages[-1]["selectedApplicantIds"] = applicant_ids

                    # Save agent state after processing message
                    agent_state = chat_agents[chat_id].get_state()
                    agent_state['job_id'] = getattr(chat_agents[chat_id], '_job_id', job_id)
                    agent_state['user_id'] = getattr(chat_agents[chat_id], '_user_id', user_id)
                    with get_db() as db:
                        save_agent_state(db, chat_id, agent_state)
                        
                except Exception as e:
                    logger.error(
                        "Error during websocket processing, continuing in background: %s",
                        str(e),
                    )
                    logger.error("WebSocket processing error traceback: %s", traceback.format_exc())
                    logger.debug("WebSocket error details - Type: %s, Args: %s", type(e).__name__, e.args)
                    
                    # Log context for debugging
                    logger.debug("Chat ID: %s, Job ID: %s, User ID: %s", chat_id, job_id, user_id)
                    if 'enhanced_message' in locals():
                        logger.debug("Enhanced message length: %s", len(enhanced_message))
                    if 'applicant_ids' in locals():
                        logger.debug("Applicant IDs: %s", applicant_ids)
                    
                    # Detach websocket and continue running task in background
                    chat_agents[chat_id].detach_websocket()

                    processing_task = chat_tasks.get(chat_id)
                    background_task = asyncio.create_task(
                        continue_agent_processing(chat_id, processing_task, chat_agents[chat_id])
                    )
                    background_tasks.add(background_task)
                finally:
                    chat_tasks.pop(chat_id, None)
                
            except WebSocketDisconnect:
                # Client disconnected, break out of the loop
                logger.info("WebSocket disconnected for chat %s", current_chat_id)
                break
            except json.JSONDecodeError as e:
                logger.error("Invalid JSON received: %s", str(e))
                try:
                    await websocket.send_json({
                        "type": "error",
                        "content": f"Invalid JSON: {str(e)}"
                    })
                except:
                    # If we can't send, the connection is probably closed
                    break
            except Exception as e:
                logger.error("Error processing message: %s", str(e))
                try:
                    await websocket.send_json({
                        "type": "error",
                        "content": f"Error processing message: {str(e)}"
                    })
                except:
                    # If we can't send, the connection is probably closed
                    break
            
    except WebSocketDisconnect:
        logger.info("WebSocket connection closed for chat %s", current_chat_id)
    except Exception as e:
        logger.error("WebSocket connection error: %s", str(e))
    finally:
        # Handle websocket disconnection
        if current_chat_id and current_chat_id in chat_agents:
            agent = chat_agents[current_chat_id]
            logger.info(
                "WebSocket disconnected for chat %s, detaching agent to continue in background",
                current_chat_id,
            )

            # Detach websocket but keep agent running
            agent.detach_websocket()

            processing_task = chat_tasks.get(current_chat_id)
            if processing_task and not processing_task.done():
                background_task = asyncio.create_task(
                    continue_agent_processing(current_chat_id, processing_task, agent)
                )
                background_tasks.add(background_task)

            # Save final state
            try:
                agent_state = agent.get_state()
                agent_state['job_id'] = getattr(agent, '_job_id', None)
                agent_state['user_id'] = getattr(agent, '_user_id', None)
                with get_db() as db:
                    save_agent_state(db, current_chat_id, agent_state)
            except Exception as e:
                logger.error("Error saving final state: %s", str(e))
        
        logger.info(
            "WebSocket connection cleanup completed for chat %s", current_chat_id
        )

# Resume processing endpoint
async def process_resume(file: UploadFile, temp_dir: str, user_id: str):
    """Process a single resume file."""
    # Ensure only PDF files are processed
    if file.content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        return {"filename": file.filename, "status": "error", "detail": "Unsupported file type. Only PDF is allowed."}
    temp_file_path = os.path.join(temp_dir, file.filename)
    
    # Save the uploaded file temporarily
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Process the resume using the parsing agent
    try:
        markdown_resume = await parse_and_register_applicant(temp_file_path, user_id)
        
        # Optionally, upload the original resume to S3
        if s3_utils.is_s3_enabled():
            s3_bucket = os.environ.get("S3_BUCKET")
            s3_key = f"resumes/{file.filename}"
            s3_utils.upload_file_to_s3(temp_file_path, s3_bucket, s3_key)
            
        return {"filename": file.filename, "status": "processed", "resume_markdown": markdown_resume}
    except Exception as e:
        return {"filename": file.filename, "status": "error", "detail": str(e)}
    finally:
        # Clean up the temporary file
        os.remove(temp_file_path)

@app.post("/resumes/upload")
async def upload_resumes(files: List[UploadFile] = File(...), user=Depends(get_current_user)):
    """Upload and process one or more resume files."""
    temp_dir = "temp_resumes"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    with get_db() as db:
        enforce_applicant_limit(db, user)

    tasks = [process_resume(file, temp_dir, user.user_id) for file in files]
    results = await asyncio.gather(*tasks)
    
    # Clean up the temporary directory
    shutil.rmtree(temp_dir)
    
    return results

# Applicant endpoints
@app.post("/applicants")
def create_new_applicant(applicant: ApplicantCreate, user=Depends(get_current_user)):
    """Create a new applicant or update existing one by email."""
    with get_db() as db:
        enforce_applicant_limit(db, user)
        socials_data = [social.dict() for social in applicant.socials] if applicant.socials else None
        db_applicant = create_applicant(
            db,
            user.user_id,
            email=applicant.email,
            first_name=applicant.first_name,
            last_name=applicant.last_name,
            resume_markdown=applicant.resume_markdown,
            phone_number=applicant.phone_number,
            socials=socials_data
        )
        return db_applicant.to_dict()

@app.get("/applicants")
def get_applicants(skip: int = 0, limit: int = 20, search: Optional[str] = None, user=Depends(get_current_user)):
    """Get applicants with pagination."""
    logger.debug(f"GET /applicants - skip={skip}, limit={limit}, search={search}, user_id={user.user_id}")
    try:
        with get_db() as db:
            applicants = get_all_applicants(db, user.user_id, skip=skip, limit=limit, search=search)
            logger.debug(f"Retrieved {len(applicants)} applicants from database")
            result = [applicant.to_dict(include_applications=False) for applicant in applicants]
            logger.debug(f"Returning {len(result)} applicants after serialization")
            return result
    except Exception as e:
        logger.error(f"Error in get_applicants: {str(e)}")
        logger.error(f"Error traceback: {traceback.format_exc()}")
        raise

@app.get("/applicants/{applicant_id}")
def get_applicant_details(applicant_id: str, response: Response, user=Depends(get_current_user)):
    """Get a specific applicant by ID."""
    with get_db() as db:
        applicant = get_applicant(db, user.user_id, applicant_id)
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        data = applicant.to_dict()
        if applicant.updated_at:
            response.headers["Last-Modified"] = applicant.updated_at.strftime("%a, %d %b %Y %H:%M:%S GMT")
        response.headers["ETag"] = applicant.applicant_id
        return data

@app.get("/applicants/email/{email}")
def get_applicant_by_email_endpoint(email: str, response: Response, user=Depends(get_current_user)):
    """Get a specific applicant by email."""
    with get_db() as db:
        applicant = get_applicant_by_email(db, user.user_id, email)
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        data = applicant.to_dict()
        if applicant.updated_at:
            response.headers["Last-Modified"] = applicant.updated_at.strftime("%a, %d %b %Y %H:%M:%S GMT")
        response.headers["ETag"] = applicant.applicant_id
        return data

@app.put("/applicants/{applicant_id}")
def update_applicant_details(applicant_id: str, applicant: ApplicantUpdate, user=Depends(get_current_user)):
    """Update an applicant's details."""
    with get_db() as db:
        update_data = {k: v for k, v in applicant.dict().items() if v is not None}
        db_applicant = update_applicant(db, user.user_id, applicant_id, **update_data)
        if not db_applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        return db_applicant.to_dict()

@app.delete("/applicants/{applicant_id}")
def delete_applicant_record(applicant_id: str, user=Depends(get_current_user)):
    """Delete an applicant and all associated data."""
    with get_db() as db:
        if delete_applicant(db, user.user_id, applicant_id):
            return {"message": "Applicant deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Applicant not found")

# Social media endpoints
@app.post("/applicants/{applicant_id}/socials")
def add_social_media(applicant_id: str, social: SocialCreate, user=Depends(get_current_user)):
    """Add a social media link for an applicant."""
    with get_db() as db:
        # Check if applicant exists
        applicant = get_applicant(db, user.user_id, applicant_id)
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        
        db_social = add_social(db, user.user_id, applicant_id, social.platform, social.url)
        return db_social.to_dict()

@app.get("/applicants/{applicant_id}/socials")
def get_applicant_social_media(applicant_id: str, user=Depends(get_current_user)):
    """Get all social media links for an applicant."""
    with get_db() as db:
        # Check if applicant exists
        applicant = get_applicant(db, user.user_id, applicant_id)
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")
        
        socials = get_applicant_socials(db, user.user_id, applicant_id)
        return [social.to_dict() for social in socials]

@app.delete("/socials/{social_id}")
def delete_social_media(social_id: str, user=Depends(get_current_user)):
    """Delete a social media link."""
    with get_db() as db:
        if delete_social(db, user.user_id, social_id):
            return {"message": "Social media link deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Social media link not found")

# ---------------------------------------------------------------------------
# Scan database for potential applicant fits
# ---------------------------------------------------------------------------

@app.get("/jobs/{job_id}/scan-db")
async def scan_db_for_potential_fits(job_id: str, user=Depends(get_current_user)):
    """Scan all applicants and create applications when they look like a fit."""
    logger.info("Starting scan-db for job_id: %s", job_id)
    trace_id = "trace_" + str(uuid.uuid4())
    # Store user_id early so we don't rely on the detached user ORM instance
    user_id = user.user_id
    with get_db() as db:
        job = get_job(db, user.user_id, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        job_description = merge_title_description(
            job.job_title, job.job_description
        )  # Extract job description before session closes
        
        # Get all applicants
        applicants = get_all_applicants(db, user.user_id, skip=0, limit=0)
        logger.info("Found %s total applicants", len(applicants))
        
        # Get existing applications for this job to filter out applicants who already applied
        existing_applications = get_job_applications(db, user.user_id, job_id, skip=0, limit=0)
        existing_applicant_ids = {app.applicant_id for app in existing_applications}
        logger.info(
            "Found %s existing applications for this job",
            len(existing_applications),
        )
        
        # Filter out applicants who already have applications for this job
        new_applicants = [app for app in applicants if app.applicant_id not in existing_applicant_ids]
        logger.info("Found %s new applicants to evaluate", len(new_applicants))
        
        # Extract necessary data from SQLAlchemy objects before session closes
        applicant_data = []
        for applicant in new_applicants:
            applicant_data.append({
                "applicant_id": applicant.applicant_id,
                "first_name": applicant.first_name,
                "last_name": applicant.last_name,
                "email": applicant.email,
                "resume_markdown": applicant.resume_markdown
            })

    semaphore = asyncio.Semaphore(SCAN_DB_CONCURRENCY)
    accepted: List[dict] = []

    async def evaluate(applicant_data):
        async with semaphore:
            try:
                fit = await is_potential_fit(job_description, applicant_data['resume_markdown'], trace_id)
            except Exception:
                fit = None
            if fit and fit.fit_score > 0:
                with get_db() as db:
                    create_job_application(
                        db,
                        user_id,
                        job_id,
                        applicant_data['applicant_id'],
                        fit_score=fit.fit_score,
                        short_reason=fit.short_reason,
                    )
                accepted.append({
                    "applicant_id": applicant_data['applicant_id'],
                    "first_name": applicant_data['first_name'],
                    "last_name": applicant_data['last_name'],
                    "email": applicant_data['email'],
                    "fit_score": fit.fit_score,
                    "short_reason": fit.short_reason,
                })
                logger.info(
                    "Accepted applicant: %s", applicant_data["applicant_id"]
                )

    async def event_generator():
        total = len(applicant_data)
        logger.info("Starting evaluation of %s applicants", total)
        processed = 0
        # Immediately inform client about total applicants to be scanned
        yield {
            "data": json.dumps(
                {
                    "processed": processed,
                    "total": total,
                    "accepted_count": 0,
                    "complete": False,
                }
            )
        }

        tasks = [asyncio.create_task(evaluate(app_data)) for app_data in applicant_data]
        for task in asyncio.as_completed(tasks):
            await task
            processed += 1
            logger.info(
                "Processed %s/%s applicants", processed, total
            )
            yield {
                "data": json.dumps(
                    {
                        "processed": processed,
                        "total": total,
                        "accepted_count": len(accepted),
                        "complete": False,
                    }
                )
            }
        logger.info("Scan completed. Accepted %s applicants", len(accepted))
        yield {"data": json.dumps({"processed": total, "total": total, "accepted": accepted, "complete": True})}

    return EventSourceResponse(event_generator())

# Job Application endpoints
@app.post("/applications")
def create_application(application: JobApplicationCreate, user=Depends(get_current_user)):
    """Create a new job application."""
    with get_db() as db:
        db_application = create_job_application(
            db,
            user.user_id,
            job_id=application.job_id,
            applicant_id=application.applicant_id,
            status=application.status,
            notes=application.notes,
            fit_score=application.fit_score,
            short_reason=application.short_reason
        )
        return db_application.to_dict()

@app.post("/applications/assign")
def assign_applicant_to_job_endpoint(assignment: AssignApplicantToJob, user=Depends(get_current_user)):
    """Assign an applicant to a job by email address (merges on email)."""
    with get_db() as db:
        application, error = assign_applicant_to_job(
            db,
            user.user_id,
            job_id=assignment.job_id,
            email=assignment.email,
            status=assignment.status,
            notes=assignment.notes,
            fit_score=assignment.fit_score,
            short_reason=assignment.short_reason
        )
        if error:
            raise HTTPException(status_code=404, detail=error)
        return application.to_dict()

@app.post("/applications/bulk-assign")
def bulk_assign_endpoint(payload: BulkAssign, user=Depends(get_current_user)):
    with get_db() as db:
        applications = bulk_assign_applicants(
            db,
            user.user_id,
            job_id=payload.job_id,
            emails=payload.emails,
            status=payload.status,
            notes=payload.notes,
        )
        return [app.to_dict() for app in applications]

@app.get("/jobs/{job_id}/applications")
def get_job_applications_endpoint(job_id: str, status: Optional[str] = None, skip: int = 0, limit: int = 20, user=Depends(get_current_user)):
    """Get applications for a job with optional status filter and pagination."""
    with get_db() as db:
        job = get_job(db, user.user_id, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        applications = get_job_applications(db, user.user_id, job_id, skip=skip, limit=limit)
        if status:
            applications = [app for app in applications if getattr(app, 'status', None) == status]
        return [app.to_dict() for app in applications]

@app.get("/applicants/{applicant_id}/applications")
def get_applicant_applications_endpoint(applicant_id: str, skip: int = 0, limit: int = 20, user=Depends(get_current_user)):
    """Get applications for a specific applicant with pagination."""
    with get_db() as db:
        applicant = get_applicant(db, user.user_id, applicant_id)
        if not applicant:
            raise HTTPException(status_code=404, detail="Applicant not found")

        applications = get_applicant_applications(db, user.user_id, applicant_id, skip=skip, limit=limit)
        return [app.to_dict() for app in applications]

@app.put("/applications/{application_id}/status")
def update_application_status_endpoint(application_id: str, status_update: ApplicationStatusUpdate, user=Depends(get_current_user)):
    """Update the status of a job application."""
    with get_db() as db:
        application = update_application_status(
            db,
            user.user_id,
            application_id=application_id,
            status=status_update.status,
            notes=status_update.notes
        )
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        return application.to_dict()

@app.delete("/applications/{application_id}")
def delete_application(application_id: str, user=Depends(get_current_user)):
    """Delete a job application."""
    with get_db() as db:
        if delete_job_application(db, user.user_id, application_id):
            return {"message": "Application deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Application not found")

@app.get("/chats/{chat_id}/status")
def get_chat_status(chat_id: str):
    """Get the current status of a chat/agent."""
    if chat_id in chat_agents:
        agent = chat_agents[chat_id]
        return {
            "chat_id": chat_id,
            "active": True,
            "background_mode": agent.is_background_mode,
            "websocket_connected": agent.websocket is not None,
            "trace_id": agent.trace_id,
            "chat_name": agent.chat_name,
            "message_count": len(agent.messages)
        }
    else:
        # Check if we have saved state in database
        with get_db() as db:
            state = get_agent_state(db, chat_id)
            if state:
                return {
                    "chat_id": chat_id,
                    "active": False,
                    "background_mode": False,
                    "websocket_connected": False,
                    "trace_id": state.get('trace_id'),
                    "chat_name": state.get('chat_name'),
                    "message_count": len(state.get('messages', []))
                }
            else:
                raise HTTPException(status_code=404, detail="Chat not found")

@app.get("/chats/{chat_id}/messages")
def get_chat_messages(chat_id: str, skip: int = 0, limit: Optional[int] = 50):
    """Get messages for a chat with pagination."""
    if chat_id in chat_agents:
        # Get from active agent
        agent = chat_agents[chat_id]
        messages = agent.messages
        if skip or limit:
            messages = messages[skip:skip + limit if limit else None]
        return {
            "chat_id": chat_id,
            "messages": messages,
            "total_count": len(agent.messages),
            "is_active": True,
            "background_mode": agent.is_background_mode
        }
    else:
        # Get from database
        with get_db() as db:
            state = get_agent_state(db, chat_id)
            if state:
                messages = state.get('messages', [])
                limited_messages = messages[skip:skip + limit if limit else None]
                return {
                    "chat_id": chat_id,
                    "messages": limited_messages,
                    "total_count": len(messages),
                    "is_active": False,
                    "background_mode": False
                }
            else:
                raise HTTPException(status_code=404, detail="Chat not found")

@app.post("/chats/{chat_id}/reconnect")
async def reconnect_to_chat(chat_id: str, user=Depends(get_current_user)):
    """Reconnect to a chat that might be running in background mode."""
    user_id = user.user_id
    if chat_id not in chat_agents:
        # Try to load from database
        with get_db() as db:
            state = get_agent_state(db, chat_id)
            if not state:
                raise HTTPException(status_code=404, detail="Chat not found")
            
            # Recreate agent without websocket (will be attached when websocket connects)
            job_description = state['job_description']
            if state.get('job_id'):
                job = get_job(db, user_id, state['job_id'])
                if job:
                    job_description = merge_title_description(
                        job.job_title, job.job_description
                    )
            
            agent = GitHubAgent.load_from_memory(
                trace_id=state['trace_id'],
                conversation_history=state['conversation_history'],
                job_description=job_description,
                websocket=None,  # No websocket for now
                messages=state.get('messages', []),
                chat_name=state.get('chat_name'),
                user_id=user_id,
            )
            agent._job_id = state.get('job_id')
            chat_agents[chat_id] = agent
    
    agent = chat_agents[chat_id]
    return {
        "chat_id": chat_id,
        "status": "ready_for_reconnection",
        "background_mode": agent.is_background_mode,
        "message_count": len(agent.messages),
        "trace_id": agent.trace_id
    }

async def cleanup_inactive_agents():
    """Clean up agents that have been inactive for a while."""
    inactive_threshold = 3600  # 1 hour
    current_time = datetime.datetime.now()
    
    to_remove = []
    for chat_id, agent in chat_agents.items():
        # Check if agent has been inactive (no recent messages)
        if agent.messages:
            last_message_time = datetime.datetime.fromisoformat(agent.messages[-1]['timestamp'])
            if (current_time - last_message_time).total_seconds() > inactive_threshold:
                if agent.is_background_mode:  # Only clean up agents not connected to websockets
                    to_remove.append(chat_id)
        
    for chat_id in to_remove:
        logger.info("Cleaning up inactive agent: %s", chat_id)
        # Save final state before cleanup
        try:
            agent_state = chat_agents[chat_id].get_state()
            agent_state['job_id'] = getattr(chat_agents[chat_id], '_job_id', None)
            agent_state['user_id'] = getattr(chat_agents[chat_id], '_user_id', None)
            with get_db() as db:
                save_agent_state(db, chat_id, agent_state)
        except Exception as e:
            logger.error(
                "Error saving state during cleanup for %s: %s", chat_id, str(e)
            )
        
        del chat_agents[chat_id]

@app.post("/admin/cleanup")
async def manual_cleanup():
    """Manually trigger cleanup of inactive agents."""
    await cleanup_inactive_agents()
    return {"message": "Cleanup completed", "active_agents": len(chat_agents)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 