@echo off
echo ================================================
echo       MR.CFO UNIFIED SERVER LAUNCHER
echo ================================================
echo.
echo Starting all services in one server...
echo - Authentication Service
echo - Expense Management
echo - Sales Management  
echo - Invoice Generator
echo - Analytics Dashboard
echo.
echo Access at: http://localhost:5000
echo.
python unified_server.py
pause