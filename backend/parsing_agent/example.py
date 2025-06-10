import asyncio
from .agent import parse_resume_from_pdf

# This is an example of how to use the resume parsing agent.
# You can run this file directly to test the agent.
if __name__ == "__main__":
    # Create a dummy pdf file for testing
    # In a real scenario, you would have a PDF file path.
    # For example: path = "/path/to/your/resume.pdf"
    path = "/Users/ahmedibrahim/Downloads/01_Moradirad_Resume.pdf"
    
    async def main():
        print(f"Parsing resume from: {path}")
        try:
            md_out = await parse_resume_from_pdf(path)
            print("--- Parsed Resume (Markdown) ---")
            print(md_out)
            print("---------------------------------")
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Please ensure you have a valid PDF file at the specified path.")
            print("Also, check if you have installed the required dependencies:")
            print("- pdf2image, pillow, PyPDF2")
            print("- poppler (system library)")


    # In a notebook, you would run:
    # md = await parse_resume_from_pdf(path)
    # print(md)
    #
    # To run the async function from a script, we use asyncio.run()
    asyncio.run(main()) 