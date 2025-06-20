import asyncio
import logging
from log_config import configure_logging
from .agent import parse_resume_from_pdf

configure_logging()
logger = logging.getLogger(__name__)

# This is an example of how to use the resume parsing agent.
# You can run this file directly to test the agent.
if __name__ == "__main__":
    # Create a dummy pdf file for testing
    # In a real scenario, you would have a PDF file path.
    # For example: path = "/path/to/your/resume.pdf"
    path = "/Users/ahmedibrahim/Downloads/01_Moradirad_Resume.pdf"
    
    async def main():
        logger.info("Parsing resume from: %s", path)
        try:
            md_out = await parse_resume_from_pdf(path)
            logger.info("--- Parsed Resume (Markdown) ---")
            logger.info(md_out)
            logger.info("---------------------------------")
        except Exception as e:
            logger.error("An error occurred: %s", e)
            logger.error(
                "Please ensure you have a valid PDF file at the specified path."
            )
            logger.error(
                "Also, check if you have installed the required dependencies:"
            )
            logger.error("- pdf2image, pillow, PyPDF2")
            logger.error("- poppler (system library)")


    # In a notebook, you would run:
    # md = await parse_resume_from_pdf(path)
    # print(md)
    #
    # To run the async function from a script, we use asyncio.run()
    asyncio.run(main()) 