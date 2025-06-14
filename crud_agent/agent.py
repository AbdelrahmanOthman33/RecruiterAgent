import os
import uuid
import datetime
from dataclasses import dataclass
from typing import Callable, Awaitable

from dotenv import load_dotenv
from agents import Agent, Runner, RunConfig, ItemHelpers, set_default_openai_key

try:  # Support import path depending on installation layout
    from recruiter_agent.tools import (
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
        get_job_id,
    )
except ModuleNotFoundError:  # Fallback when package lives under backend/
    from backend.recruiter_agent.tools import (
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
        get_job_id,
    )


load_dotenv(override=True)
set_default_openai_key(os.getenv("OPENAI_API_KEY"))


@dataclass
class ToolContext:
    summarize: Callable[[str, str], Awaitable[str]]
    send_event: Callable[[str, str], Awaitable[None]]


class CrudAgent:
    """Agent with CRUD tools for managing applicants and jobs."""

    def __init__(self, websocket=None):
        self.trace_id = f"trace_{uuid.uuid4()}"
        self.websocket = websocket
        self.conversation_history = [
            {
                "role": "system",
                "content": (
                    "You manage applicants and job applications using the provided"
                    " database tools."
                ),
            }
        ]
        self.messages = []
        self.chat_name = None

        self.summarizer_agent = Agent(
            name="Summarizer Agent",
            instructions=(
                "summarize the llm response in a concise manner, focusing on key "
                "points."
            ),
            model="gpt-4.1-nano-2025-04-14",
        )

        self.agent = Agent[
            ToolContext
        ](
            name="CRUD Agent",
            instructions="""
            - Use the tools to create, update and retrieve applicants or job applications.
            - Ask for clarification when information is missing.
            - Be factual and concise.
            """,
            model="o3-mini",
            tools=[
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
                get_job_id,
            ],
        )

    async def send_event(self, event_type: str, content: str):
        if self.websocket:
            try:
                await self.websocket.send_json({"type": event_type, "content": content})
            except Exception:
                pass
        self.messages.append(
            {
                "type": event_type,
                "content": content,
                "timestamp": str(datetime.datetime.now()),
                "is_user": False,
            }
        )
        if event_type == "message":
            self.conversation_history.append({"role": "assistant", "content": content})

    async def summarize(self, text: str, additional_instructions: str = "") -> str:
        result = await Runner.run(
            self.summarizer_agent,
            f"additional instructions: {additional_instructions} \n text to be summarized:{text}",
            run_config=RunConfig(trace_id=self.trace_id),
        )
        if result is None:
            return text
        return result.final_output_as(str)

    async def stream(self, messages, context: ToolContext):
        result = Runner.run_streamed(
            self.agent,
            input=messages,
            run_config=RunConfig(trace_id=self.trace_id),
            context=context,
        )
        try:
            async for event in result.stream_events():
                if event.type == "run_item_stream_event":
                    if event.item.type == "message_output_item":
                        output = ItemHelpers.text_message_output(event.item)
                        await self.send_event("message", output)
        finally:
            await self.send_event("complete", "done")
        return result

    async def chat(self, message: str):
        self.conversation_history.append({"role": "user", "content": message})
        self.messages.append(
            {
                "type": "message",
                "content": message,
                "timestamp": str(datetime.datetime.now()),
                "is_user": True,
            }
        )
        context = ToolContext(summarize=self.summarize, send_event=self.send_event)
        result = await self.stream(self.conversation_history, context)
        if result and hasattr(result, "to_input_list"):
            self.conversation_history = result.to_input_list()
        return result


def crud_agent_tool(websocket=None):
    """Return a tool wrapping the CRUD agent."""
    return CrudAgent(websocket=websocket).agent.as_tool(
        tool_name="crud_agent_tool",
        tool_description=(
            "Use this Agent to manage applicants and job applications with CRUD operations."
        ),
    )
