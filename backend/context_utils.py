from typing import List
from database.models import Applicant


def apply_mention_markup(text: str, applicants: List[Applicant]) -> str:
    """Replace @ mentions in text with span markup for known applicants."""
    for applicant in applicants:
        full_name = f"@{applicant.first_name} {applicant.last_name}"
        text = text.replace(
            full_name,
            f'<span class="mention" data-id="{applicant.applicant_id}">{full_name}</span>'
        )
    return text


def build_applicant_context(applicants: List[Applicant]) -> str:
    """Return a formatted applicant context wrapped in <added context> tags."""
    if not applicants:
        return ""

    lines = [
        "The following applicants are being discussed in this message:",
    ]
    for applicant in applicants:
        lines.append(
            f"**{applicant.first_name} {applicant.last_name}** (ID: {applicant.applicant_id})"
        )
        lines.append(f"Email: {applicant.email}")
        if applicant.phone_number:
            lines.append(f"Phone: {applicant.phone_number}")
        lines.append(f"Resume Summary:\n{applicant.resume_markdown[:500]}...")
        lines.append("---")

    context_body = "\n".join(lines)
    return f"\n<added context>\n{context_body}\n</added context>"
