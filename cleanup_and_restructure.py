#!/usr/bin/env python3
"""
Mr.CFO - Cleanup and Restructure Script
Organizes scattered files into proper deployment structure
"""

import os
import shutil
import json
from pathlib import Path

def create_directory_structure():
    """Create the new directory structure"""
    directories = [
        'app/backend/data',
        'app/frontend',
        'deployment/scripts',
        'docs',
        'scripts'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")

def move_core_files():
    """Move core application files"""
    moves = [
        # Backend
        ('single_server.py', 'app/backend/server.py'),
        
        # Frontend (if exists)
        ('frontend', 'app/frontend'),
        
        # Data
        ('backend/data', 'app/backend/data'),
        
        # Documentation
        ('START_HERE.md', 'README.md'),
        ('DEPLOYMENT_STRUCTURE.md', 'docs/DEPLOYMENT_STRUCTURE.md'),
        ('FIXES_SUMMARY.md', 'docs/FIXES_SUMMARY.md'),
        ('PROJECT_INDEX.md', 'docs/PROJECT_INDEX.md'),
        ('INTEGRATION_GUIDE.md', 'docs/INTEGRATION_GUIDE.md'),
        ('SINGLE_SERVER_GUIDE.md', 'docs/SINGLE_SERVER_GUIDE.md'),
        ('SYSTEM_ANALYSIS_REPORT.md', 'docs/SYSTEM_ANALYSIS_REPORT.md'),
    ]
    
    for src, dst in moves:
        if os.path.exists(src):
            try:
                if os.path.isdir(src):
                    if os.path.exists(dst):
                        shutil.rmtree(dst)
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
                print(f"✅ Moved: {src} → {dst}")
            except Exception as e:
                print(f"❌ Failed to move {src}: {e}")

def create_deployment_files():
    """Create deployment configuration files"""
    
    # requirements.txt
    requirements = """Flask==2.3.3
Flask-CORS==4.0.0
"""
    with open('app/backend/requirements.txt', 'w') as f:
        f.write(requirements)
    
    # Dockerfile
    dockerfile = """FROM python:3.9-slim
WORKDIR /app
COPY app/backend/requirements.txt .
RUN pip install -r requirements.txt
COPY app/ .
EXPOSE 5000
CMD ["python", "backend/server.py"]
"""
    with open('deployment/Dockerfile', 'w') as f:
        f.write(dockerfile)
    
    # docker-compose.yml
    compose = """version: '3.8'
services:
  mrcfo:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./app/backend/data:/app/backend/data
    environment:
      - FLASK_ENV=production
"""
    with open('deployment/docker-compose.yml', 'w') as f:
        f.write(compose)
    
    # Start script
    start_script = """#!/bin/bash
cd app/backend
python server.py
"""
    with open('deployment/scripts/start.sh', 'w') as f:
        f.write(start_script)
    
    # Make script executable
    os.chmod('deployment/scripts/start.sh', 0o755)
    
    print("✅ Created deployment files")

def create_setup_script():
    """Create setup script"""
    setup_script = """#!/usr/bin/env python3
import subprocess
import os

def setup():
    print("🚀 Setting up Mr.CFO...")
    
    # Install backend dependencies
    print("📦 Installing backend dependencies...")
    subprocess.run(["pip", "install", "-r", "app/backend/requirements.txt"])
    
    # Install frontend dependencies if package.json exists
    if os.path.exists("app/frontend/package.json"):
        print("📦 Installing frontend dependencies...")
        os.chdir("app/frontend")
        subprocess.run(["npm", "install"])
        subprocess.run(["npm", "run", "build"])
        os.chdir("../..")
    
    print("✅ Setup complete!")
    print("🌐 Run: python app/backend/server.py")

if __name__ == "__main__":
    setup()
"""
    with open('scripts/setup.py', 'w') as f:
        f.write(setup_script)
    
    print("✅ Created setup script")

def cleanup_old_files():
    """Remove old scattered files"""
    files_to_remove = [
        'test_invoice.html',
        'build_and_run.bat',
        'build_and_run.py',
        'run_all.bat',
        'run_all.py',
        'package.json',  # Root package.json if exists
    ]
    
    directories_to_remove = [
        'backend',  # Old backend directory
    ]
    
    for file in files_to_remove:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"🗑️  Removed: {file}")
            except Exception as e:
                print(f"❌ Failed to remove {file}: {e}")
    
    for directory in directories_to_remove:
        if os.path.exists(directory):
            try:
                shutil.rmtree(directory)
                print(f"🗑️  Removed directory: {directory}")
            except Exception as e:
                print(f"❌ Failed to remove {directory}: {e}")

def create_main_readme():
    """Create main README.md"""
    readme = """# 🏢 Mr.CFO - Business Management System

Complete business management system for textile industry with AI-powered analytics.

## 🚀 Quick Start

### Option 1: Python Setup
```bash
python scripts/setup.py
python app/backend/server.py
```

### Option 2: Docker
```bash
cd deployment
docker-compose up -d
```

## 📁 Project Structure

```
Mr.CFO/
├── app/                    # Main application
│   ├── backend/           # Flask server
│   └── frontend/          # React frontend
├── deployment/            # Docker & deployment configs
├── docs/                  # Documentation
└── scripts/              # Utility scripts
```

## 🌐 Access

- **Application**: http://localhost:5000
- **Admin**: admin@test.com / admin123
- **Biller**: biller@test.com / biller123

## 📚 Documentation

See `docs/` folder for detailed documentation.

## 🔧 Development

1. Backend: `cd app/backend && python server.py`
2. Frontend: `cd app/frontend && npm start`

## 📦 Features

- 💰 Revenue & Expense Tracking
- 🧾 Invoice Generation
- 📊 Analytics Dashboard
- 🤖 AI Anomaly Detection
- 👥 User Management
- 📱 Responsive Design

---
Built with ❤️ for textile business management
"""
    with open('README.md', 'w') as f:
        f.write(readme)
    
    print("✅ Created main README.md")

def main():
    """Main restructuring function"""
    print("🔧 Starting Mr.CFO restructuring...")
    print("=" * 50)
    
    # Create new structure
    create_directory_structure()
    
    # Move files
    move_core_files()
    
    # Create deployment files
    create_deployment_files()
    
    # Create setup script
    create_setup_script()
    
    # Create main README
    create_main_readme()
    
    # Cleanup (commented out for safety)
    # cleanup_old_files()
    
    print("=" * 50)
    print("✅ Restructuring complete!")
    print("\n🚀 Next steps:")
    print("1. Review the new structure")
    print("2. Run: python scripts/setup.py")
    print("3. Test: python app/backend/server.py")
    print("4. Clean up old files manually if satisfied")

if __name__ == "__main__":
    main()