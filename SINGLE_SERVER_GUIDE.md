# 🚀 Mr.CFO Single Server Guide

## 🎯 **Single Server Solution**

One server serves **both frontend and backend** on the same port!

## 🔧 **How to Run**

### **Option 1: Auto Build & Run (Recommended)**
```bash
python build_and_run.py
```

### **Option 2: Windows Batch**
```bash
build_and_run.bat
```

### **Option 3: Manual Steps**
```bash
# Build frontend
cd frontend
npm install
npm run build
cd ..

# Run single server
python single_server.py
```

## 🌐 **Access**
- **Complete Application**: http://localhost:5000
- **API Status**: http://localhost:5000/api/status

## ✨ **What It Does**

1. **Builds React App** - Creates production build
2. **Serves Frontend** - Static files from Flask
3. **Provides API** - All backend endpoints
4. **Single Port** - Everything on port 5000
5. **Production Ready** - Optimized build

## 🔐 **Demo Accounts**
- **Admin**: admin@test.com / admin123
- **Biller**: biller@test.com / biller123

## 🎯 **Features**
- ✅ **Single Command** - Build and run everything
- ✅ **One Port** - Frontend + Backend on 5000
- ✅ **Production Build** - Optimized React app
- ✅ **Full API** - All backend functionality
- ✅ **Auto Demo Users** - Ready to test
- ✅ **Data Persistence** - JSON file storage

## 📁 **Architecture**
```
Single Server (Port 5000)
├── Frontend (React Build) - Served as static files
├── Backend API (/api/*) - Flask endpoints
├── Authentication - JWT tokens
├── Database - JSON files
└── File Storage - Local filesystem
```

**Perfect for**: Development, Testing, Small Deployments, Demos

**System Status**: 🟢 **READY TO USE**