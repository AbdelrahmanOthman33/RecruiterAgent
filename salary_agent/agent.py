import os

import httpx
from dotenv import load_dotenv
from agents import Agent, function_tool, Runner, RunConfig, set_default_openai_key


@function_tool
async def fetch_levels_fyi(role: str, location: str = "") -> str:
    """Fetch salary data from Levels.fyi"""
    params = {"search": role}
    if location:
        params["location"] = location
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get("https://www.levels.fyi/jobs.json", params=params)
        resp.raise_for_status()
        return resp.text


@function_tool
async def fetch_glassdoor(role: str, location: str = "") -> str:
    """Fetch salary data from Glassdoor"""
    query = f"{role} salary {location}".strip()
    url = f"https://www.glassdoor.com/Salaries/{query.replace(' ', '-')}.htm"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


@function_tool
async def fetch_payscale(role: str, location: str = "") -> str:
    """Fetch salary data from Payscale"""
    query = f"{role} salary {location}".strip().replace(" ", "%20")
    url = f"https://www.payscale.com/research/US/Job={query}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


@function_tool
async def fetch_salary_com(role: str, location: str = "") -> str:
    """Fetch salary data from Salary.com"""
    query = role.replace(" ", "-")
    url = f"https://www.salary.com/research/salary/search?keyword={query}&location={location}".rstrip("&")
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


@function_tool
async def fetch_indeed(role: str, location: str = "") -> str:
    """Fetch salary data from Indeed"""
    url = f"https://www.indeed.com/career/{role.replace(' ', '-')}/salaries/{location.replace(' ', '-')}".rstrip("/")
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


@function_tool
async def fetch_bls(series_id: str) -> str:
    """Fetch salary data from the Bureau of Labor Statistics by series ID."""
    url = f"https://api.bls.gov/publicAPI/v2/timeseries/data/{series_id}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


class SalaryResearchAgent:
    """Agent for collecting salary data from multiple sources."""

    def __init__(self):
        load_dotenv(override=True)
        set_default_openai_key(os.getenv("OPENAI_API_KEY"))
        self.agent = Agent(
            name="Salary Research Agent",
            instructions="""
            Collect salary information from various sources including Levels.fyi, Glassdoor, Payscale, Salary.com, Indeed and the Bureau of Labor Statistics. Use the available tools to gather data for the provided job title, company, location, and years of experience. Summarize the data and provide a short salary report.
            """,
            tools=[
                fetch_levels_fyi,
                fetch_glassdoor,
                fetch_payscale,
                fetch_salary_com,
                fetch_indeed,
                fetch_bls,
            ],
            model="o3-mini",
        )

    async def run(self, prompt: str) -> str:
        result = await Runner.run(self.agent, prompt, run_config=RunConfig())
        if result:
            return result.final_output_as(str)
        return ""
