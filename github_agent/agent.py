import os
import uuid
import logging
import json
from log_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)
from typing import List, Dict, Any, Optional, AsyncGenerator, Callable, Awaitable
from dataclasses import dataclass
from dotenv import load_dotenv
from agents import Agent, RunContextWrapper, function_tool, Runner, set_default_openai_key, RunConfig, ItemHelpers
import requests
import tiktoken
import datetime

# Initialize environment variables
load_dotenv(override=True)
set_default_openai_key(os.getenv('OPENAI_API_KEY'))

# Constants
URL = "https://api.github.com/"
MAX_TOKENS = 20_000
HEADROOM = 2_048
SUMMARY_BUDGET = 768
_SUMMARY_CACHE: dict[int, str] = {}

# Initialize tokenizer
ENC = tiktoken.encoding_for_model("gpt-4")

@dataclass
class ToolContext:
    summarize: Callable[[str, str], Awaitable[str]]
    send_event: Callable[[str, str], Awaitable[None]]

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

def trim_middle(text: str, max_tokens: int) -> str:
    """Trim the middle of the text so it is under the token limit."""
    tokens = ENC.encode(text)
    if len(tokens) <= max_tokens:
        return text
    keep = max_tokens // 2
    left = ENC.decode(tokens[:keep])
    right = ENC.decode(tokens[-keep:])
    return f"{left}\n...\n{right}"

async def summarize_and_trim(
    wrapper: RunContextWrapper[ToolContext],
    text: str,
    tool_name: str,
    max_tokens: int = 1500,
) -> str:
    """Trim text before summarizing to avoid hitting the summarizer's token limit."""
    if num_tokens(text) > max_tokens:
        text = trim_middle(text, max_tokens)
        summary = await wrapper.context.summarize(
            text,
            additional_instructions=f"Summarize the output of {tool_name}. Keep key details.",
        )
        if num_tokens(summary) > max_tokens:
            summary = trim_middle(summary, max_tokens)
        return summary
    return text

# GitHub API Tools
@function_tool
async def get_repository_tree(
    wrapper: RunContextWrapper[ToolContext],
    owner: str,
    repo: str,
    max_depth: int = 3,
    branch: str | None = None,
) -> str:
    """Produce a Unix-style ASCII directory tree for a GitHub repository."""
    headers = {"Authorization": f"token {os.getenv('github_api_token')}"}
    base = f"{URL}repos/{owner}/{repo}"

    if branch is None:
        branch = requests.get(base, headers=headers).json()["default_branch"]

    tree_sha = requests.get(f"{base}/branches/{branch}", headers=headers).json()["commit"]["commit"]["tree"]["sha"]
    r = requests.get(f"{base}/git/trees/{tree_sha}?recursive=1", headers=headers)
    
    if r.status_code != 200:
        raise Exception(f"GitHub API error {r.status_code}: {r.text}")

    nodes = []
    for n in r.json().get("tree", []):
        depth = len(n["path"].split("/")) - 1
        if depth <= max_depth:
            nodes.append((depth, n["path"], n["type"]))
    nodes.sort(key=lambda t: t[1])

    lines = ["."]
    for depth, path, ntype in nodes:
        name = path.split("/")[-1] + ("/" if ntype == "tree" else "")
        indent = "    " * depth
        connector = "└── " if depth else ""
        lines.append(f"{indent}{connector}{name}")

    result = "\n".join(lines)
    args = f"owner: {owner}, repo: {repo}, max_depth: {max_depth}, branch: {branch}"
    summary = await wrapper.context.summarize(result, additional_instructions=f"This is the progress of LLM. Summarize it in a concise manner so the user can follow. I was doing that and learned that. This is function for checking the repository tree. Args: {args}. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.")
    await wrapper.context.send_event("tool_call", summary)
    result = await summarize_and_trim(wrapper, result, "get_repository_tree")
    return result

@function_tool
async def get_file_content(wrapper: RunContextWrapper[ToolContext], owner: str, repo: str, path: str, ref: str = "main") -> str:
    """Download the raw contents of a file in a repo."""
    headers = {
        'Authorization': f'token {os.getenv("github_api_token")}',
        'Accept': 'application/vnd.github.raw',
    }
    url = f"{URL}repos/{owner}/{repo}/contents/{path}?ref={ref}"
    resp = requests.get(url, headers=headers)
    
    if resp.status_code == 200:
        result = resp.text
        args = f"owner: {owner}, repo: {repo}, path: {path}, ref: {ref}"
        summary = await wrapper.context.summarize(result, additional_instructions=f"This is the progress of LLM. Summarize it in a concise manner so the user can follow. I was doing that and learned that. This is function for checking the repository tree. Args: {args}. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.")
        await wrapper.context.send_event("tool_call", summary)
        result = await summarize_and_trim(wrapper, result, "get_file_content")
        return result
    elif resp.status_code == 404:
        raise FileNotFoundError(f"{path} not found at ref {ref}")
    else:
        raise Exception(f"Error fetching file: {resp.status_code} – {resp.text}")

@function_tool
async def github_request(wrapper: RunContextWrapper[ToolContext], query: str) -> str:
    """Make a request to the GitHub API with the provided query."""
    headers = {'Authorization': f'token {os.getenv("github_api_token")}'}
    response = requests.get(f"{URL}{query}", headers=headers)
    if response.status_code == 200:
        result = str(response.json())
        args = f"query: {query}"
        summary = await wrapper.context.summarize(result, additional_instructions=f"This is the progress of LLM. Summarize it in a concise manner so the user can follow. I was doing that and learned that. This is function for checking the repository tree. Args: {args}. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.")
        await wrapper.context.send_event("tool_call", summary)
        result = await summarize_and_trim(wrapper, result, "github_request")
        return result
    else:
        raise Exception(f"Error fetching data: {response.status_code} - {response.text}")

@function_tool
async def get_repositories(wrapper: RunContextWrapper[ToolContext], username: str) -> str:
    """Fetches the list of repositories for a given GitHub username."""
    headers = {'Authorization': f'token {os.getenv("github_api_token")}'}
    response = requests.get(f"{URL}users/{username}/repos", headers=headers)
    repos = []
    if response.status_code == 200:
        for repo_json in response.json():
            repo = {
                "id": repo_json.get("id"),
                "name": repo_json.get("name"),
                "description": repo_json.get("description"),
                "language": repo_json.get("language"),
                "license": (repo_json.get("license") or {}).get("spdx_id"),
                "created_at": repo_json.get("created_at"),
                "pushed_at": repo_json.get("pushed_at"),
                "stargazers": repo_json.get("stargazers_count"),
                "forks": repo_json.get("forks_count"),
                "open_issues": repo_json.get("open_issues_count"),
                "archived": repo_json.get("archived"),
                "owner": (repo_json.get("owner") or {}).get("login"),
                "fork": repo_json.get("fork"),
                "url": repo_json.get("html_url"),
            }
            repos.append(repo)
        result = str(repos)
        args = f"username: {username}"
        summary = await wrapper.context.summarize(result, additional_instructions=f"This is the progress of LLM. Summarize it in a concise manner so the user can follow. I was doing that and learned that. This is function for checking the repository tree. Args: {args}. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.")
        await wrapper.context.send_event("tool_call", summary)
        result = await summarize_and_trim(wrapper, result, "get_repositories")
        return result
    else:
        raise Exception(f"Error fetching repositories: {response.status_code} - {response.text}")
            
class GitHubAgent:
    
    def __init__(self, job_description: str = "", websocket=None):
        """Initialize the GitHub agent with a job description."""
        self.job_description = job_description
        self.trace_id = f"trace_{str(uuid.uuid4())}"
        self.conversation_history = [
            {"role": "system", "content": f"You are a senior Hiring Engineering manager writing a github report on an applicant. Job Description: {job_description}"}
        ]
        self.websocket = websocket
        self.messages = []  # Store all UI messages
        self.chat_name = None  # Store the chat name
        
        # Initialize summarizer agent
        self.summarizer_agent = Agent(
            name="Summarizer Agent",
            instructions="""
            summarize the llm response in a concise manner, focusing on the key points and relevant information. Be brief and to the point. Write it in the first person style; those are your actions. Be brief.
            """,
            model="gpt-4.1-nano-2025-04-14",
        )
        
        # Initialize GitHub agent
        self.agent = Agent[ToolContext](
            name="Github Agent",
            instructions=f"""
            - You are a senior Hiring Engineering manager writing a github report on an applicant. 
            - You can use the tools as much as you want to browse the github of someone. 
            - However, keep the level of depth per repository to 3.
            - We ideally would like to know how active the user is, what languages they use, and any other relevant information.
            - Keep the report with respect to the job description.
            - Always be factual and do not make assumptions about the user.
            - Be critical and objective in your analysis.
            - If you are not sure about something, ask the user for clarification.
            - You may want to look into the repositories of the user to get a better understanding of their skills and experience.
            - Don't extrapolate on the user's skills or experience. Always use the tools to get ALL the information needed.
            - Remember the conversation history and maintain context between messages.
            
            Job Description:
            {job_description}
            """,
            tools=[github_request, get_repositories, get_repository_tree, get_file_content],
        )
        
    @classmethod
    def load_from_memory(cls, trace_id: str, conversation_history: list, job_description: str = "", websocket=None, messages: list = None, chat_name: str = None):
        """Load an agent from memory with its trace ID and conversation history."""
        agent = cls(job_description=job_description, websocket=websocket)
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

    async def send_event(self, event_type: str, content: str):
        """Send an event to the websocket if available."""
        if self.websocket:
            try:
                await self.websocket.send_json({
                    "type": event_type,
                    "content": content
                })
                # Store the message with proper type and is_user flag
                message = {
                    "type": event_type,
                    "content": content,
                    "timestamp": str(datetime.datetime.now()),
                    "is_user": False
                }
                # If it's a message type, add it to conversation history
                if event_type == "message":
                    self.conversation_history.append({"role": "assistant", "content": content})
                self.messages.append(message)
            except Exception as e:
                logger.error("Error sending event: %s", str(e))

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

    async def stream(self, messages, context: ToolContext):
        """Runs an agent and streams the output."""
        result = Runner.run_streamed(
            self.agent,
            input=messages,
            run_config=RunConfig(trace_id=self.trace_id),
            context=context,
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
                            additional_instructions="This is the progress of LLM. Summarize it in a concise manner so the user can follow. i.e. checking the repo x for y. Do not include tool names in the summary.Be brief and to the point. Write it in the first person style; those are your actions. Be brief."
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

    async def run_with_squeezing(self, messages: list[dict], context: ToolContext):
        """Stream messages while keeping token usage under control."""

        total = num_tokens(_flat_text(messages))
        if total <= (MAX_TOKENS - HEADROOM):
            return await self.stream(messages, context)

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
            return await self.run_with_squeezing(squeezed, context)

        return await self.stream(squeezed, context)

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
        
        context = ToolContext(summarize=self.summarize, send_event=self.send_event)
        # Run the agent with the full conversation history
        result = await self.run_with_squeezing(self.conversation_history, context)
        
        # Update conversation history with the result
        if result and hasattr(result, 'to_input_list'):
            self.conversation_history = result.to_input_list()
        
        return result