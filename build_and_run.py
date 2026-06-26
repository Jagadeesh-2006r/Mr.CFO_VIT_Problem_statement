#!/usr/bin/env python3
"""
Build Frontend and Run Single Server
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_frontend():
    """Build React frontend"""
    print("🔨 Building React frontend...")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        return False
    
    os.chdir(frontend_dir)
    
    # Install dependencies if needed
    if not Path("node_modules").exists():
        print("📦 Installing npm dependencies...")
        result = subprocess.run(["npm", "install"], shell=True)
        if result.returncode != 0:
            print("❌ Failed to install dependencies!")
            return False
    
    # Build the project
    print("🏗️ Building production build...")
    result = subprocess.run(["npm", "run", "build"], shell=True)
    if result.returncode != 0:
        print("❌ Build failed!")
        return False
    
    os.chdir("..")
    print("✅ Frontend build completed!")
    return True

def run_single_server():
    """Run the single server"""
    print("🚀 Starting single server...")
    subprocess.run([sys.executable, "single_server.py"])

if __name__ == "__main__":
    print("=" * 50)
    print("🏢 MR.CFO SINGLE SERVER BUILDER")
    print("=" * 50)
    
    if build_frontend():
        run_single_server()
    else:
        print("❌ Build failed. Cannot start server.")
        sys.exit(1)