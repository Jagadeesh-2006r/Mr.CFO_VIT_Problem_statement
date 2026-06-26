#!/usr/bin/env python3
"""
Single Server Runner for Mr.CFO
Runs both backend and frontend in one command
"""

import os
import sys
import subprocess
import threading
import time
import signal
import webbrowser
from pathlib import Path

class MrCFOServer:
    def __init__(self):
        self.processes = {}
        self.running = True
        self.base_dir = Path(__file__).parent
        
    def run_backend(self):
        """Run backend server"""
        backend_dir = self.base_dir / "backend"
        os.chdir(backend_dir)
        
        print("🚀 Starting Backend Server...")
        process = subprocess.Popen([
            sys.executable, "unified_server.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        self.processes['backend'] = process
        
        # Monitor backend output
        for line in iter(process.stdout.readline, ''):
            if not self.running:
                break
            print(f"[BACKEND] {line.strip()}")
            
    def run_frontend(self):
        """Run frontend server"""
        frontend_dir = self.base_dir / "frontend"
        os.chdir(frontend_dir)
        
        # Wait for backend to start
        time.sleep(3)
        
        print("🎨 Starting Frontend Server...")
        process = subprocess.Popen([
            "npm", "start"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, shell=True)
        
        self.processes['frontend'] = process
        
        # Monitor frontend output
        for line in iter(process.stdout.readline, ''):
            if not self.running:
                break
            print(f"[FRONTEND] {line.strip()}")
            
    def open_browser(self):
        """Open browser after servers start"""
        time.sleep(8)  # Wait for both servers
        if self.running:
            print("🌐 Opening browser...")
            webbrowser.open('http://localhost:3000')
            
    def stop_all(self):
        """Stop all processes"""
        print("\n🛑 Stopping all servers...")
        self.running = False
        
        for name, process in self.processes.items():
            if process and process.poll() is None:
                print(f"Stopping {name}...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    
    def run(self):
        """Run all servers"""
        print("=" * 60)
        print("🏢 MR.CFO - COMPLETE BUSINESS MANAGEMENT SYSTEM")
        print("=" * 60)
        print("Starting all services...")
        print()
        
        try:
            # Start backend in thread
            backend_thread = threading.Thread(target=self.run_backend, daemon=True)
            backend_thread.start()
            
            # Start frontend in thread
            frontend_thread = threading.Thread(target=self.run_frontend, daemon=True)
            frontend_thread.start()
            
            # Open browser in thread
            browser_thread = threading.Thread(target=self.open_browser, daemon=True)
            browser_thread.start()
            
            print("✅ All servers started successfully!")
            print()
            print("🔗 Access URLs:")
            print("   Frontend: http://localhost:3000")
            print("   Backend:  http://localhost:5000")
            print()
            print("Press Ctrl+C to stop all servers")
            print("=" * 60)
            
            # Keep main thread alive
            while self.running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            pass
        finally:
            self.stop_all()

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    server.stop_all()
    sys.exit(0)

if __name__ == "__main__":
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    server = MrCFOServer()
    server.run()