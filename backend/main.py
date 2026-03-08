#!/usr/bin/env python3
"""
Unified Backend API Gateway for Heart Rate Monitoring System

This script combines all backend components into a single executable:
- FastAPI web server (API endpoints)
- UDP data processor (receives sensor data)
- Alert monitoring system
- Database initialization

Run with: python backend/main.py or python run_backend.py
"""

import threading
import time
import socket
import uvicorn
import sys
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import backend modules
from backend.api import app as fastapi_app
from backend.processor import udp_listener, process_ppg
from backend.alerts import start_alert_monitor
from backend.database import init_db

# Configure CORS for the FastAPI app
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def start_udp_processor():
    """Start UDP listener and PPG processor in background threads"""
    try:
        # Start UDP listener thread
        udp_thread = threading.Thread(target=udp_listener, daemon=True)
        udp_thread.start()
        print("✓ UDP listener thread started (port 5006)")

        # Start PPG processor thread
        processor_thread = threading.Thread(target=process_ppg, daemon=True)
        processor_thread.start()
        print("✓ PPG processor thread started")
        
        return True
    except Exception as e:
        print(f"✗ Error starting UDP processor: {e}")
        return False

def start_backend():
    """Initialize and start all backend services"""
    print("\n" + "="*60)
    print("  HEART RATE MONITORING BACKEND - INITIALIZING")
    print("="*60 + "\n")
    
    try:
        # 1. Initialize database
        print("1. Initializing database...")
        init_db()
        print("   ✓ Database ready\n")
        
        # 2. Start alert monitoring
        print("2. Starting alert monitor...")
        start_alert_monitor(interval=5)
        print("   ✓ Alert monitor active\n")
        
        # 3. Start UDP processor (listener + processor)
        print("3. Starting data pipeline...")
        if not start_udp_processor():
            print("   ⚠ Warning: UDP processor may have issues, continuing anyway...\n")
        else:
            print()
        
        print("="*60)
        print("  ALL BACKEND SERVICES INITIALIZED SUCCESSFULLY")
        print("="*60 + "\n")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Error initializing backend services: {e}\n")
        return False

def find_available_port(start_port=8001, max_attempts=10):
    """Find an available port for the FastAPI server"""
    for attempt in range(max_attempts):
        port = start_port + attempt
        try:
            test_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            test_sock.bind(('0.0.0.0', port))
            test_sock.close()
            return port
        except OSError:
            continue
    
    return None

def main():
    """Main entry point - unified pipeline execution"""
    try:
        # Start all backend services
        if not start_backend():
            print("Failed to initialize backend services")
            return 1
        
        # Find an available port
        port = find_available_port(start_port=8001)
        if port is None:
            print("✗ Could not find an available port for FastAPI server")
            return 1
        
        print("4. Starting FastAPI server...")
        print(f"   ✓ Starting on port {port}\n")
        print("="*60)
        print(f"  API ENDPOINTS AVAILABLE:")
        print(f"  • Live data:  http://localhost:{port}/live")
        print(f"  • Summary:    http://localhost:{port}/summary")
        print(f"  • Upload:     http://localhost:{port}/upload")
        print(f"  • UploadFile: http://localhost:{port}/upload/file")
        print(f"  • Report:     http://localhost:{port}/report")
        print(f"  • Report PDF: http://localhost:{port}/report/pdf")
        print(f"  • Docs:       http://localhost:{port}/docs")
        print("="*60 + "\n")
        
        # Run FastAPI server (blocking call)
        uvicorn.run(
            "backend.main:fastapi_app",
            host="0.0.0.0",
            port=port,
            reload=False,
            log_level="info"
        )
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n" + "="*60)
        print("  SHUTTING DOWN...")
        print("="*60)
        print("Backend services stopped gracefully")
        return 0
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit(main())