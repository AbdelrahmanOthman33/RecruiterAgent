from pydantic import BaseModel
from agents import Agent, RunConfig, Runner, ModelSettings


class FitScanOutput(BaseModel):
    short_reason: str
    fit_score: int

scan_agent = Agent(
    name="Fit Scanner",
    instructions=(
        "Evaluate whether the applicant meets the job requirements. "
        "Return JSON matching the FitScanOutput model. "
        "If the applicant doesn't meet the minimum qualifications, return a "
        "fit_score of 0."
    ),
    model="o3-mini",
    output_type=FitScanOutput,
)

async def is_potential_fit(job_description: str, resume_markdown: str, trace_id: str) -> FitScanOutput:
    prompt = (
        f"<Job description>\n{job_description}\n</Job description>\n\n"
        f"<Resume>\n{resume_markdown}\n</Resume>\n\n"
        "Return a short_reason explaining the decision in one sentence and a fit_score between 0 and 10. "
        "Give a fit_score of 0 if the applicant doesn't meet the minimum qualifications."
        "The fit_score should be proportional to the number of preferred requirements met."
    )
    result = await Runner.run(scan_agent, prompt, run_config=RunConfig(trace_id=trace_id))
    output = result.final_output_as(FitScanOutput)
    return output
