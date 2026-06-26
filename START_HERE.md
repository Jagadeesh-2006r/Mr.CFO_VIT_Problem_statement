# 🚀 Mr.CFO - Quick Start Guide

## One-Command Startup

### Option 1: Python Script (Recommended)
```bash
python run_all.py
```

### Option 2: Windows Batch File
```bash
run_all.bat
```

### Option 3: NPM Script
```bash
npm start
```

## What Happens
1. **Backend Server** starts on `http://localhost:5000`
2. **Frontend Server** starts on `http://localhost:3000`
3. **Browser** opens automatically to `http://localhost:3000`

## First Time Setup
```bash
cd frontend
npm install
cd ..
python run_all.py
```

## Manual Control
- **Backend Only**: `cd backend && python unified_server.py`
- **Frontend Only**: `cd frontend && npm start`
- **Stop All**: Press `Ctrl+C`

## Access Points
- 🎨 **Frontend Dashboard**: http://localhost:3000
- 🔧 **Backend API**: http://localhost:5000
- 📊 **API Status**: http://localhost:5000/api/status

## Default Login
- **Admin**: admin@hth.com / Admin@123
- **Biller**: biller1@hth.com / Biller@123

**System Status**: 🟢 Ready to Use!