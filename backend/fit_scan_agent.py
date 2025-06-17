from pydantic import BaseModel
from agents import Agent, Runner, ModelSettings


class FitScanOutput(BaseModel):
    add: bool

scan_agent = Agent(
    name="Fit Scanner",
    instructions=(
        "Determine if the applicant should be added to the job pipeline. "
        "Return JSON matching the FitScanOutput model."
    ),
    model="gpt-4.1-nano-2025-04-14",
    model_settings=ModelSettings(temperature=0, max_tokens=16),
    output_type=FitScanOutput,
    return_json=True,
)

async def is_potential_fit(job_description: str, resume_markdown: str) -> bool:
    prompt = (
        f"Job description:\n{job_description}\n\n"
        f"Resume:\n{resume_markdown}\n\n"
        "Should we add this applicant?"
    )
    result = await Runner.run(scan_agent, prompt)
    output = result.final_output_as(FitScanOutput)
    return bool(output.add)
