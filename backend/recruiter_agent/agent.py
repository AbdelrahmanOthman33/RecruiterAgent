from dataclasses import dataclass
import os
import uuid
import logging
import json
from log_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)
from typing import Awaitable, Callable, List, Dict, Any, Optional, AsyncGenerator
from dotenv import load_dotenv
from agents import (
    Agent,
    function_tool,
    Runner,
    set_default_openai_key,
    RunConfig,
    ItemHelpers,
    WebSearchTool,
    RunContextWrapper,
)
from github_agent.agent import GitHubAgent
import tiktoken
import datetime
from recruiter_agent.tools import *
from salary_agent import SalaryResearchAgent

# Initialize environment variables
load_dotenv(override=True)
set_default_openai_key(os.getenv('OPENAI_API_KEY'))

MAX_TOKENS = 20_000
HEADROOM = 2_048
SUMMARY_BUDGET = 768
_SUMMARY_CACHE: dict[int, str] = {}

# Initialize tokenizer
ENC = tiktoken.encoding_for_model("gpt-4")

def flat_text(messages):
    """Turn any message into a string that we can feed to the tokenizer safely."""
    parts = []
    for m in messages:
        if "content" in m:
            parts.append(f"{m.get('role', 'assistant')}: {m['content']}")
        elif "tool" in m:
            snippet = str(m.get("input", ""))[:200]
            parts.append(f"tool:{m['tool']} {snippet}")
        elif "result" in m:
            snippet = str(m["result"])[:200]
            parts.append(f"tool_result {snippet}")
        else:
            parts.append(str(m)[:200])
    return "\n".join(parts)

def _msg_text(m: dict) -> str:
    """Coerce a conversation item into a text representation."""
    if "role" in m and "content" in m:
        return f"{m['role']}: {m['content']}"
    if "content" in m:
        return str(m["content"])
    return json.dumps(m)

def _flat_text(msgs: list[dict]) -> str:
    """Utility: concat messages exactly as the tokenizer sees them."""
    return "\n".join(_msg_text(m) for m in msgs)

def num_tokens(text: str) -> int:
    return len(ENC.encode(text))

@function_tool
async def github_agent(wrapper: RunContextWrapper[ToolContext], input: str):
    """
    input: the input to the github agent. Should be a string; human readable input.
    Use this Agent to get information about the applicants github profile. 
    It can do anything like reading repositories, reading files, etc. 
    This is a very smart agent. Instruct it as if it was a human.
    i.e. input: "Can you tell me the repos of the username x"
    abilities: get all the repos, read the tree structure of the repos, read the files of the repos, use github api to get information, etc.
    - always provide the username of the applicant in the input.
    """
    agent = GitHubAgent(job_description=wrapper.context.job_description, websocket=wrapper.context.websocket).agent
    result = await Runner.run(
        agent,
        input,
        run_config=RunConfig(trace_id=wrapper.context.trace_id),
        context=wrapper.context
    )
    result = result.final_output_as(str)
    return result

class RecruiterAgent:
    def __init__(self, job_description: str = "", websocket=None, user_id: str | None = None):
        self._user_id = user_id
        self.job_id = get_job_id(job_description, user_id) if user_id else None
        """Initialize the GitHub agent with a job description."""
        self.job_description = job_description
        self.trace_id = f"trace_{str(uuid.uuid4())}"
        self.conversation_history = [
            {"role": "system", "content": f"You are a senior recruiter that is helping a staff recruiter evaluate applicants for a job. Job Description: <job_description>{job_description}</job_description>"}
        ]
        self.websocket = websocket
        self.messages = []  # Store all UI messages
        self.chat_name = None  # Store the chat name
        self.github_agent_tool = GitHubAgent(job_description=job_description, websocket=websocket).agent.as_tool(tool_name="github_agent_tool", tool_description="Use this Agent to get information about the applicants github profile. It can do anything like reading repositories, reading files, etc. This is a very smart agent. Instruct it as if it was a human.")
        
        # Initialize summarizer agent
        self.summarizer_agent = Agent(
            name="Summarizer Agent",
            instructions="""
            summarize the llm response in a concise manner, focusing on the key points and relevant information. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.
            """,
            model="gpt-4.1-nano-2025-04-14",
        )
        search_agent = Agent(
            name="Search Agent",
            instructions="""
            search the web for information about the applicants.
            """,
            tools=[WebSearchTool()],
        )
        search_agent_tool = search_agent.as_tool(tool_name="search_agent_tool", tool_description="Use this Agent to search the web for information about the applicants. It can do anything like reading repositories, reading files, etc. This is a very smart agent. Instruct it as if it was a human.")

        # Salary research agent
        salary_agent_tool = SalaryResearchAgent().agent.as_tool(
            tool_name="salary_research_tool",
            tool_description="Use this Agent to gather salary information for specific roles and levels from various sources.",
        )
        
        # Initialize Recruiter agent
        self.agent = Agent(
            name="Recruiter Agent",
            instructions=f"""
            - You are a senior recruiter that is helping a staff recruiter evaluate applicants for a job.
            - You will be given a job description and a list of applicants.
            - Use the github_agent tool to get information about the applicants github profile.
            - Always look at the applicant resume, education, experience, skills, etc.
            - You can get information about the applicants from your tools as much as you want.
            - You should use tools to take actions like disqualifying applicants.
            - When you don't have enough information, ask the user for clarification.
            - You should be critical and objective in your analysis.
            - You should be factual and do not make assumptions about the user.
            - Gather all information needed to take a decision.
            - Be as comprehensive as possible in your analysis.
            - Break down the analysis into smaller steps and use tools to get information.
            - You can search the web for information about the applicants by using the search_agent_tool.
            - Always use async calls when using github_agent_tool with more than one person.
            - Job Description:
            <job_description>
            {job_description}
            </job_description>
            """,
            model="o3",
            tools=[
                github_agent,
                create_new_applicant,
                list_all_applicants,
                find_applicant_by_id,
                find_applicant_by_email,
                update_applicant_info,
                add_social_media,
                get_social_media,
                remove_social_media,
                create_application,
                get_applications_for_job,
                get_applications_for_applicant,
                update_application_status_info,
                get_job_id_from_description,
                search_agent_tool,
                salary_agent_tool,
            ],
        )

    @classmethod
    def load_from_memory(
        cls,
        trace_id: str,
        conversation_history: list,
        job_description: str = "",
        websocket=None,
        messages: list | None = None,
        chat_name: str | None = None,
        user_id: str | None = None,
    ):
        """Load an agent from memory with its trace ID and conversation history."""
        agent = cls(job_description=job_description, websocket=websocket, user_id=user_id)
        agent.trace_id = trace_id
        agent.conversation_history = conversation_history
        agent.messages = messages or []
        agent.chat_name = chat_name
        return agent

    def get_state(self):
        """Get the current state of the agent for storage."""
        return {
            "trace_id": self.trace_id,
            "conversation_history": self.conversation_history,
            "job_description": self.job_description,
            "messages": self.messages,
            "chat_name": self.chat_name
        }

    def detach_websocket(self):
        """Detach the websocket to allow background processing."""
        self.websocket = None
        logger.info(
            "Agent %s detached from websocket - continuing in background",
            self.trace_id,
        )

    @property
    def is_background_mode(self) -> bool:
        """Check if the agent is running in background mode (no websocket)."""
        return self.websocket is None

    async def send_event(self, event_type: str, content: str):
        """Send an event to the websocket if available, otherwise store in buffer."""
        # Store the message with proper type and is_user flag
        message = {
            "type": event_type,
            "content": content,
            "timestamp": str(datetime.datetime.now()),
            "is_user": False
        }
        
        # Always store the message
        self.messages.append(message)
        
        # If it's a message type, add it to conversation history
        if event_type == "message":
            self.conversation_history.append({"role": "assistant", "content": content})
        
        # Try to send via websocket if available
        if self.websocket:
            try:
                await self.websocket.send_json({
                    "type": event_type,
                    "content": content
                })
            except Exception as e:
                logger.error(
                    "Error sending event via websocket (continuing in background): %s",
                    str(e),
                )
                # Don't set websocket to None here, as it might reconnect
        else:
            # Log for background processing
            logger.info("Background processing - %s: %s", event_type, content)

    async def summarize(self, text: str, additional_instructions: str = "") -> str:
        """Summarize the given text using the summarizer agent."""
        result = await Runner.run(
            self.summarizer_agent,
            f"additional instructions: {additional_instructions} \n text to be summarized:{text}",
            run_config=RunConfig(trace_id=self.trace_id)
        )
        if result is None:
            return text
        else:
            return result.final_output_as(str)

    async def stream(self, messages):
        """Runs an agent and streams the output."""
        context = ToolContext(
            summarize=self.summarize,
            send_event=self.send_event,
            job_id=self.job_id,
            job_description=self.job_description,
            websocket=self.websocket,
            trace_id=self.trace_id,
            user_id=self._user_id,
        )
        result = Runner.run_streamed(
            self.agent,
            input=messages,
            run_config=RunConfig(trace_id=self.trace_id),
            context=context,
            max_turns=30
        )
        logger.info("=== Run starting ===")
        await self.send_event("agent_update", "Analysis started")

        try:
            async for event in result.stream_events():
                if event.type == "raw_response_event":
                    continue
                elif event.type == "agent_updated_stream_event":
                    logger.info("Agent updated: %s", event.new_agent.name)
                    await self.send_event("agent_update", f"Agent updated: {event.new_agent.name}")
                elif event.type == "run_item_stream_event":
                    if event.item.type == "tool_call_item":
                        tool = f"{event.item.raw_item.name} with arguments: {event.item.raw_item.arguments}"
                        summary_tool = await self.summarize(
                            tool,
                            additional_instructions="This is the progress of LLM. Summarize it in a concise manner so the user can follow. i.e. checking the repo x for y. Do not include tool names in the summary. Be brief and to the point. Write it in the first person style; those are your actions. Be brief."
                        )
                        logger.info("-- %s", summary_tool)
                        await self.send_event("tool_call", summary_tool)
                    elif event.item.type == "tool_call_output_item":
                        summary_tool = await self.summarize(
                            event.item.output,
                            additional_instructions="This is the progress of LLM. Summarize it in a concise manner so the user can follow. i.e. I knew x or found out that y. Be brief and to the point. Write it in the first person style; those are your actions. Be brief."
                        )
                        logger.info("-- Tool output: %s", summary_tool)
                        await self.send_event("tool_output", summary_tool)
                    elif event.item.type == "message_output_item":
                        message_output = ItemHelpers.text_message_output(event.item)
                        logger.info("-- Message output:\n %s", message_output)
                        await self.send_event("message", message_output)
                    else:
                        pass
        except Exception as e:
            logger.error("Error in stream: %s", str(e))
            await self.send_event("error", f"Error in processing: {str(e)}")
        finally:
            logger.info("=== Run complete ===")
            # Always send completion signal
            try:
                await self.send_event("complete", "Analysis complete")
            except Exception as e:
                logger.error("Error sending completion: %s", str(e))
        
        return result

    async def run_with_squeezing(self, messages: list[dict]):
        """Stream messages while keeping token usage under control."""

        total = num_tokens(_flat_text(messages))
        if total <= (MAX_TOKENS - HEADROOM):
            return await self.stream(messages)

        costs = [num_tokens(_msg_text(m)) + 1 for m in messages]
        running = sum(costs)

        target = MAX_TOKENS - HEADROOM
        cut_idx = 0
        freed = 0
        while running - freed > target and cut_idx < len(messages):
            freed += costs[cut_idx]
            cut_idx += 1

        cut_idx = max(1, cut_idx)

        prefix_key = hash(tuple(_msg_text(m) for m in messages[:cut_idx]))
        summary = _SUMMARY_CACHE.get(prefix_key)
        if summary is None:
            raw_prefix = "\n".join(_msg_text(m) for m in messages[:cut_idx])
            summary = await self.summarize(raw_prefix)
            _SUMMARY_CACHE[prefix_key] = summary

        squeezed = (
            [{"role": "system", "content": f"(previous context summarised)\n{summary}"}] +
            messages[cut_idx:]
        )

        if num_tokens(_flat_text(squeezed)) > (MAX_TOKENS - HEADROOM + SUMMARY_BUDGET):
            return await self.run_with_squeezing(squeezed)

        return await self.stream(squeezed)

    async def generate_chat_name(self, message: str) -> str:
        """Generate a chat name from the first message."""
        if not self.chat_name:
            result = await Runner.run(
                self.summarizer_agent,
                f"Summarize this message in exactly 4 words, focusing on the main topic: {message}",
                run_config=RunConfig(trace_id=self.trace_id)
            )
            if result:
                self.chat_name = result.final_output_as(str)
            else:
                self.chat_name = "New Chat"
        return self.chat_name

    async def chat(self, message: str):
        """Send a message to the GitHub agent and get a response."""
        # Add the new message to conversation history
        self.conversation_history.append({"role": "user", "content": message})
        
        # Store user message with proper type
        self.messages.append({
            "type": "message",
            "content": message,
            "timestamp": str(datetime.datetime.now()),
            "is_user": True
        })
        
        # If this is the first user message, generate a chat name
        if len(self.conversation_history) == 2:  # Only system message + first user message
            self.chat_name = await self.generate_chat_name(message)
        
        # Run the agent with the full conversation history
        result = await self.run_with_squeezing(self.conversation_history)
        
        # Update conversation history with the result
        if result and hasattr(result, 'to_input_list'):
            self.conversation_history = result.to_input_list()
        
        return result