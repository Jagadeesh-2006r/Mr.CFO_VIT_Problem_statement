#!/usr/bin/env python3
import subprocess
import sys
import os
import time

def start_backend():
    print("Starting MR.CFO Backend System...")
    
    # Try minimal backend first (no dependencies)
    if os.path.exists('minimal_backend.py'):
        print("Starting Minimal Backend...")
        try:
            subprocess.run([sys.executable, 'minimal_backend.py'], check=True)
        except KeyboardInterrupt:
            print("\nBackend stopped by user")
        except Exception as e:
            print(f"Error starting minimal backend: {e}")
            
    # Fallback to integrated backend
    elif os.path.exists('integrated_backend.py'):
        print("Starting Integrated Backend...")
        try:
            subprocess.run([sys.executable, 'integrated_backend.py'], check=True)
        except KeyboardInterrupt:
            print("\nBackend stopped by user")
        except Exception as e:
            print(f"Error starting integrated backend: {e}")
    
    else:
        print("No backend files found!")

if __name__ == '__main__':
    start_backend()