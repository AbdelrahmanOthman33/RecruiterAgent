#!/usr/bin/env python3
"""
Script to enable detailed file logging for debugging.
Run this before starting your application to enable file logging.
"""

import os
import logging
from datetime import datetime

def setup_file_logging():
    """Set up file logging with rotation."""
    
    # Create logs directory if it doesn't exist
    logs_dir = "logs"
    os.makedirs(logs_dir, exist_ok=True)
    
    # Set environment variables for detailed logging
    os.environ["LOG_LEVEL"] = "DEBUG"
    
    # Create timestamp for log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"{logs_dir}/recruiter_agent_{timestamp}.log"
    
    # Configure detailed logging
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.FileHandler(log_filename, mode='w'),  # File output
        ]
    )
    
    # Set specific loggers
    loggers_to_debug = [
        "recruiter_agent",
        "github_agent", 
        "backend",
        "__main__",
        "websockets",
        "fastapi"
    ]
    
    for logger_name in loggers_to_debug:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.DEBUG)
    
    # Suppress verbose third-party logs
    verbose_loggers = [
        "httpx",
        "httpcore", 
        "urllib3",
        "asyncio",
        "sqlalchemy.engine",
        "sqlalchemy.pool"
    ]
    
    for logger_name in verbose_loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.WARNING)
    
    print(f"✅ File logging enabled!")
    print(f"📁 Log file: {log_filename}")
    print(f"🔍 Log level: DEBUG")
    print(f"💡 To view logs in real-time: tail -f {log_filename}")
    
    return log_filename

if __name__ == "__main__":
    setup_file_logging() 