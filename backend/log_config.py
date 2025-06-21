import logging
import os
import sys
from datetime import datetime

_configured = False

def configure_logging():
    global _configured
    if _configured:
        return
    
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    
    # Create logs directory if it doesn't exist
    logs_dir = "logs"
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create timestamp for log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"{logs_dir}/recruiter_agent_{timestamp}.log"
    
    # Create a more detailed formatter
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Set up handlers
    handlers = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_filename, mode='w')  # Enable file logging
    ]
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(funcName)s(): %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers
    )
    
    # Set specific log levels for verbose libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    
    # Enable debug logging for your application modules
    app_loggers = [
        "recruiter_agent",
        "github_agent", 
        "backend",
        "__main__",
        "websockets",
        "fastapi"
    ]
    
    if level == logging.DEBUG:
        for logger_name in app_loggers:
            logging.getLogger(logger_name).setLevel(logging.DEBUG)
    
    # Log the configuration
    logger = logging.getLogger(__name__)
    logger.info(f"✅ Logging configured - Level: {level_name}")
    logger.info(f"📁 Log file: {log_filename}")
    logger.info(f"🔍 Console logging: {'enabled' if any(isinstance(h, logging.StreamHandler) for h in handlers) else 'disabled'}")
    logger.info(f"💾 File logging: enabled")
    
    _configured = True
    return log_filename

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the given name.
    This is a convenience function that ensures logging is configured.
    """
    configure_logging()
    return logging.getLogger(name)
