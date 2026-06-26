#!/usr/bin/env python3
"""
Revenue Analytics Startup Script
Automatically installs dependencies and starts the AI Revenue Analytics backend
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    try:
        print("📦 Installing AI Revenue Analytics dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "revenue_requirements.txt"])
        print("✅ Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def start_revenue_backend():
    """Start the AI Revenue Analytics backend"""
    try:
        print("🚀 Starting AI Revenue Analytics Backend...")
        print("📊 Dashboard will be available at: http://localhost:5002")
        print("🌐 Open revenue_dashboard.html in your browser")
        print("=" * 60)
        
        # Start the backend
        subprocess.run([sys.executable, "ai_revenue_analytics.py"])
        
    except KeyboardInterrupt:
        print("\n🛑 Revenue Analytics Backend stopped by user")
    except Exception as e:
        print(f"❌ Error starting backend: {e}")

if __name__ == "__main__":
    print("🎯 AI Revenue Analytics Startup")
    print("=" * 40)
    
    # Check if requirements file exists
    if not os.path.exists("revenue_requirements.txt"):
        print("❌ revenue_requirements.txt not found!")
        sys.exit(1)
    
    # Install dependencies
    if install_requirements():
        # Start the backend
        start_revenue_backend()
    else:
        print("❌ Failed to install dependencies. Please install manually:")
        print("pip install -r revenue_requirements.txt")
        sys.exit(1)