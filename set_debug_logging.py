#!/usr/bin/env python3
"""
Simple script to set debug logging level.
Run: python set_debug_logging.py
Then start your application to get detailed DEBUG logs.
"""

import os

def set_debug_logging():
    """Set LOG_LEVEL environment variable to DEBUG"""
    os.environ["LOG_LEVEL"] = "DEBUG"
    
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
            env_content[i] = "LOG_LEVEL=DEBUG\n"
            log_level_found = True
            break
    
    if not log_level_found:
        env_content.append("LOG_LEVEL=DEBUG\n")
    
    # Write back to .env file
    with open(env_file, 'w') as f:
        f.writelines(env_content)
    
    print("✅ Debug logging enabled!")
    print("📝 LOG_LEVEL=DEBUG set in .env file")
    print("🚀 Restart your application to see detailed DEBUG logs")
    print("💡 To disable debug logging, run: python set_info_logging.py")

if __name__ == "__main__":
    set_debug_logging() 