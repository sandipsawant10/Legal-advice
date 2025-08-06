#!/usr/bin/env python3
"""
Startup script for InsureBuddy backend
Ensures proper working directory and starts the server
"""
import os
import sys

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

# Change to the backend directory
os.chdir(script_dir)

# Add the backend directory to Python path
sys.path.insert(0, script_dir)

print(f"Starting server from directory: {os.getcwd()}")

# Import and run the main application
try:
    from main import app
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Error starting server: {e}")
    sys.exit(1)
