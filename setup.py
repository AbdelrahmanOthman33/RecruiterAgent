from setuptools import setup, find_packages

setup(
    name="github_agent",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.109.2",
        "uvicorn==0.27.1",
        "websockets==12.0",
        "python-dotenv==1.0.1",
        "tiktoken==0.6.0",
        "requests==2.31.0",
    ],
) 