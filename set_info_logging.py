#!/usr/bin/env python3
"""
Simple script to set info logging level (default).
Run: python set_info_logging.py
Then start your application to get normal INFO logs.
"""

import os

def set_info_logging():
    """Set LOG_LEVEL environment variable to INFO"""
    os.environ["LOG_LEVEL"] = "INFO"
    
    # Create .env file to persist the setting
    env_content = []
    env_file = ".env"
    
    # Read existing .env file if it exists
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            env_content = f.readlines()
    
    # Update or add LOG_LEVEL
    log_level_found = False
    for i, line in enumerate(env_content):
        if line.startswith("LOG_LEVEL="):
            env_content[i] = "LOG_LEVEL=INFO\n"
            log_level_found = True
            break
    
    if not log_level_found:
        env_content.append("LOG_LEVEL=INFO\n")
    
    # Write back to .env file
    with open(env_file, 'w') as f:
        f.writelines(env_content)
    
    print("✅ Info logging enabled!")
    print("📝 LOG_LEVEL=INFO set in .env file")
    print("🚀 Restart your application to see normal INFO logs")
    print("💡 To enable debug logging, run: python set_debug_logging.py")

if __name__ == "__main__":
    set_info_logging() 