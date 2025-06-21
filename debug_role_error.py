#!/usr/bin/env python3
"""
Debug script to investigate the 'role' error in websocket processing.
This script will help identify where the error is coming from.
"""

import os
import sys
import logging
from datetime import datetime
import traceback
import json

# Add the backend directory to the path
sys.path.insert(0, 'backend')

from log_config import configure_logging

# Set up detailed logging
os.environ["LOG_LEVEL"] = "DEBUG"
configure_logging()
logger = logging.getLogger(__name__)

def analyze_role_error():
    """Analyze potential sources of the 'role' error."""
    
    print("🔍 Analyzing potential 'role' error sources...")
    print("=" * 60)
    
    # Check message structure expectations
    print("\n1. Message Structure Analysis:")
    print("-" * 30)
    
    # Test different message formats that might cause 'role' errors
    test_messages = [
        {"content": "test message"},  # Missing 'role'
        {"role": "user"},  # Missing 'content'
        {"role": "user", "content": "test"},  # Valid
        {"role": "", "content": "test"},  # Empty role
        {"message": "test"},  # Wrong key
        {},  # Empty
        None,  # None
    ]
    
    for i, msg in enumerate(test_messages):
        print(f"Test {i+1}: {msg}")
        try:
            # Simulate the role access patterns found in the code
            if msg:
                role = msg.get('role', 'assistant')
                content = msg.get('content', '')
                formatted = f"{role}: {content}"
                print(f"  ✅ Success: {formatted}")
            else:
                print("  ❌ None message")
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    # Check agent state structure
    print("\n2. Agent State Analysis:")
    print("-" * 30)
    
    # Import agent modules to check their structure
    try:
        from recruiter_agent.agent import RecruiterAgent
        from github_agent.agent import GitHubAgent
        
        print("✅ Agent imports successful")
        
        # Test agent initialization
        test_agent = RecruiterAgent("Test job description")
        state = test_agent.get_state()
        
        print(f"Agent state keys: {list(state.keys())}")
        print(f"Conversation history type: {type(state.get('conversation_history', []))}")
        
        if 'conversation_history' in state:
            history = state['conversation_history']
            print(f"History length: {len(history)}")
            if history:
                print(f"First message keys: {list(history[0].keys()) if history[0] else 'Empty'}")
        
    except Exception as e:
        print(f"❌ Agent import/init error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
    
    # Check database state structure
    print("\n3. Database State Analysis:")
    print("-" * 30)
    
    try:
        from database.database import get_db
        from database.crud import get_agent_state
        
        print("✅ Database imports successful")
        
        # Note: We can't easily test database operations without real data
        print("💡 To check database states, query agent_states table manually")
        
    except Exception as e:
        print(f"❌ Database import error: {e}")
    
    # Check JSON parsing
    print("\n4. JSON Parsing Analysis:")
    print("-" * 30)
    
    # Test JSON structures that might be causing issues
    test_json_strings = [
        '{"role": "user", "content": "test"}',
        '{"message": "test"}',
        '{"role": "", "content": "test"}',
        '{"content": "test"}',
        'invalid json',
        '{}',
        'null'
    ]
    
    for i, json_str in enumerate(test_json_strings):
        print(f"JSON Test {i+1}: {json_str}")
        try:
            parsed = json.loads(json_str)
            role = parsed.get('role') if parsed else None
            print(f"  ✅ Parsed, role: {role}")
        except Exception as e:
            print(f"  ❌ Parse error: {e}")
    
    print("\n" + "=" * 60)
    print("🎯 Recommendations for debugging:")
    print("1. Enable DEBUG logging: export LOG_LEVEL=DEBUG")
    print("2. Check recent agent_states in database for malformed data")
    print("3. Monitor WebSocket messages for missing 'role' fields")
    print("4. Check conversation_history structure in agent states")
    print("5. Look for None values in message processing")

def check_recent_logs():
    """Check recent log files for 'role' errors."""
    
    print("\n📋 Checking recent logs for 'role' errors...")
    print("-" * 40)
    
    # Check if logs directory exists
    logs_dir = "logs"
    if os.path.exists(logs_dir):
        log_files = [f for f in os.listdir(logs_dir) if f.endswith('.log')]
        log_files.sort(reverse=True)  # Most recent first
        
        for log_file in log_files[:3]:  # Check last 3 log files
            log_path = os.path.join(logs_dir, log_file)
            print(f"\nChecking {log_file}:")
            try:
                with open(log_path, 'r') as f:
                    lines = f.readlines()
                    role_errors = [line for line in lines if "'role'" in line.lower() and "error" in line.lower()]
                    
                    if role_errors:
                        print(f"  Found {len(role_errors)} 'role' error(s):")
                        for error in role_errors[:5]:  # Show first 5
                            print(f"    {error.strip()}")
                    else:
                        print("  No 'role' errors found")
            except Exception as e:
                print(f"  Error reading log: {e}")
    else:
        print("No logs directory found. Run with file logging enabled to create logs.")

if __name__ == "__main__":
    print("🐛 Role Error Debug Script")
    print(f"Started at: {datetime.now()}")
    
    analyze_role_error()
    check_recent_logs()
    
    print(f"\n✅ Debug analysis complete at {datetime.now()}")
    print("\n💡 Next steps:")
    print("1. Run your application with DEBUG logging")
    print("2. Reproduce the error") 
    print("3. Check the detailed logs for the exact source")
    print("4. Look at the traceback information") 