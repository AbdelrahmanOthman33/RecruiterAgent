from pydantic import BaseModel
from agents import Agent, RunConfig, Runner, ModelSettings


class FitScanOutput(BaseModel):
    add: bool
    short_reason: str
    fit_score: int

scan_agent = Agent(
    name="Fit Scanner",
    instructions=(
        "Determine if the applicant should be added to the job pipeline. "
        "Return JSON matching the FitScanOutput model."
    ),
    model="o3-mini",
    output_type=FitScanOutput,
)

async def is_potential_fit(job_description: str, resume_markdown: str, trace_id: str) -> FitScanOutput:
    prompt = (
        f"<Job description>\n{job_description}\n</Job description>\n\n"
        f"<Resume>\n{resume_markdown}\n</Resume>\n\n"
        "If the applicant is a potential fit, return True. If not, return False. "
        "The reason should be concise and to the point. "
        "The reason should be a single sentence. "
        "Should we add this applicant?"
        "Consider the minimum requirements of the job description and the resume."
        "If the minimum requirments aren't mentioned, consider the type of job and the experience of the applicant."
        "The fit score should be a number between 0 and 100. 100 is the highest fit score."
    )
    result = await Runner.run(scan_agent, prompt, run_config=RunConfig(trace_id=trace_id))
    output = result.final_output_as(FitScanOutput)
    return output
