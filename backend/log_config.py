import logging
import os
import sys

_configured = False

def configure_logging():
    global _configured
    if _configured:
        return
    
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    
    # Create a more detailed formatter
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            # Uncomment the line below to also log to a file
            # logging.FileHandler("app.log")
        ]
    )
    
    # Set specific log levels for verbose libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    # Enable debug logging for your application modules
    if level == logging.DEBUG:
        logging.getLogger("recruiter_agent").setLevel(logging.DEBUG)
        logging.getLogger("github_agent").setLevel(logging.DEBUG)
        logging.getLogger("backend").setLevel(logging.DEBUG)
        logging.getLogger("__main__").setLevel(logging.DEBUG)
    
    _configured = True

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the given name.
    This is a convenience function that ensures logging is configured.
    """
    configure_logging()
    return logging.getLogger(name)
