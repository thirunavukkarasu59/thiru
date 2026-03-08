#!/usr/bin/env python3
"""
Simple launcher for the unified backend API gateway.

Run this script to start the complete heart rate monitoring backend:
- FastAPI web server
- UDP data processor
- Alert monitoring
- Database services

Usage: python run_backend.py
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the backend
from backend.main import main

if __name__ == "__main__":
    exit(main())