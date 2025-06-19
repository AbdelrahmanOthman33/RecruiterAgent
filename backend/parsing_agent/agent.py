from __future__ import annotations

import base64
import io
import json
from typing import List, Tuple

from pdf2image import convert_from_path
from PIL import Image
from PyPDF2 import PdfReader

from dataclasses import dataclass
from agents import Agent, Runner, ModelSettings, function_tool, RunContextWrapper
from database.crud import create_applicant, get_applicant_by_email, add_social, json_to_markdown
from database.database import get_db
from .models import Social


@dataclass
class ToolContext:
    user_id: str

# --------------------------------------------------------------------------- #
# 1) PDF → JPEG → Base‑64 helpers
# --------------------------------------------------------------------------- #


def pdf_to_base64_images(
    pdf_path: str,
    max_pages: int = 3,
    dpi: int = 150,
    jpeg_quality: int = 60,
) -> List[str]:
    """Convert up to *max_pages* from *pdf_path* into Base‑64 JPEG strings."""

    images = convert_from_path(
        pdf_path,
        dpi=dpi,
        first_page=1,
        last_page=max_pages,
        fmt="jpeg",
    )

    b64_pages: List[str] = []
    for img in images:
        if img.mode != "RGB":
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
        buf.seek(0)
        b64_pages.append(base64.b64encode(buf.read()).decode("utf-8"))
    return b64_pages


# --------------------------------------------------------------------------- #
# 2) Embedded text + links extractor
# --------------------------------------------------------------------------- #


def extract_text_and_links(
    pdf_path: str,
    max_pages: int = 3,
) -> Tuple[str, List[str]]:
    """Return concatenated text and list of URI links from the first *max_pages*."""

    reader = PdfReader(pdf_path)
    text_parts: List[str] = []
    links: List[str] = []

    for page in reader.pages[:max_pages]:
        # Text
        text_parts.append(page.extract_text() or "")

        # Hyperlink annotations
        if "/Annots" in page:  # type: ignore[operator]
            for annot_ref in page["/Annots"]:  # type: ignore[index]
                annot = annot_ref.get_object()
                if annot.get("/Subtype") == "/Link":
                    action = annot.get("/A", {})
                    uri = action.get("/URI")
                    if uri:
                        links.append(str(uri))

    # Deduplicate links while preserving order
    seen = set()
    unique_links = []
    for lnk in links:
        if lnk not in seen:
            seen.add(lnk)
            unique_links.append(lnk)

    return "\\n".join(text_parts), unique_links


# --------------------------------------------------------------------------- #
# 3) Vision + text agent declaration
# --------------------------------------------------------------------------- #

@function_tool
def register_applicant(
    wrapper: RunContextWrapper[ToolContext],
    first_name: str,
    last_name: str,
    email: str,
    phone_number: str = None,
    socials: List[Social] = None,
    resume_markdown: str = None,
):
    """
    Registers a new applicant or updates an existing one in the database.

    :param first_name: Applicant's first name.
    :param last_name: Applicant's last name.
    :param email: Applicant's email address.
    :param phone_number: Applicant's phone number.
    :param socials: A list of social media links as Pydantic models.
    :param resume_markdown: The applicant's resume in Markdown format. This SHOULD BE VALID MARKDOWN.
    """
    # Ensure we have valid resume data
    if not resume_markdown:
        resume_markdown = "# Resume\n\nNo resume data provided."
    else:
        # Check if the resume_markdown might actually be JSON data
        try:
            # Try to parse as JSON first
            if resume_markdown.strip().startswith('{') and resume_markdown.strip().endswith('}'):
                resume_json = json.loads(resume_markdown)
                # Convert JSON to markdown
                resume_markdown = json_to_markdown(resume_json)
                if not resume_markdown.strip():
                    resume_markdown = "# Resume\n\nResume data could not be converted from JSON format."
        except (json.JSONDecodeError, Exception):
            # If it's not valid JSON, assume it's already markdown
            pass
    
    with get_db() as db:
        # Check if applicant already exists
        db_applicant = get_applicant_by_email(db, wrapper.context.user_id, email)
        if not db_applicant:
            # Create new applicant
            db_applicant = create_applicant(
                db,
                wrapper.context.user_id,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                resume_markdown=resume_markdown,
            )
        
        # Add social media links
        if socials:
            for social in socials:
                add_social(db, wrapper.context.user_id, db_applicant.applicant_id, social.platform, social.url)
        
        return f"Successfully registered applicant {first_name} {last_name} with email {email}."


resume_parser_agent = Agent(
    name="Resume Parser",
    instructions=(
        "You will receive **raw PDF text + hyperlink list**, followed by image "
        "renderings of the same pages. If the text and image disagree, trust "
        "the text layer. Using **both sources**, first output a single, well‑structured "
        "Markdown document containing: contact info, summary, experience, "
        "education, projects, skills, links, and any other relevant résumé "
        "sections. Use proper Markdown headings and bullets. "
        "After generating the markdown, extract the applicant's name, email, phone number, and social media links. "
        "Then, call the `register_applicant` tool to save the applicant's information to the database."
    ),
    model="gpt-4.1-nano",
    model_settings=ModelSettings(temperature=0.2, max_tokens=2048),
    tools=[register_applicant],
)

# --------------------------------------------------------------------------- #
# 4) High‑level convenience wrapper as a tool
# --------------------------------------------------------------------------- #

async def parse_and_register_applicant(pdf_path: str, user_id: str) -> str:
    """
    Parses a resume from a PDF, registers the applicant, and returns the markdown.
    """
    # 1. Extract embedded text + links
    text, links = extract_text_and_links(pdf_path)

    # 2. Rasterise first ≤3 pages
    pages_b64 = pdf_to_base64_images(pdf_path)

    # 3. Build multimodal message
    text_block = "## Raw PDF Text\\n" + text.strip()
    if links:
        text_block += "\\n\\n## Links Found\\n" + "\\n".join(f"- {u}" for u in links)

    content = [
        {"type": "input_text", "text": text_block}
    ] + [
        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{b64}"}
        for b64 in pages_b64
    ]

    # 4. Run agent
    context = ToolContext(user_id=user_id)
    result = await Runner.run(
        resume_parser_agent,
        input=[{"role": "user", "content": content}],
        context=context,
    )
    
    # The final output should be the markdown from the agent.
    # The agent will also call the register_applicant tool.
    return result.final_output