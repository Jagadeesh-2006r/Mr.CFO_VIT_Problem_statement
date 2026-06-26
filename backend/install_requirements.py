import subprocess
import sys

def install_package(package):
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        print(f"SUCCESS: {package} installed successfully")
        return True
    except subprocess.CalledProcessError:
        print(f"ERROR: Failed to install {package}")
        return False

def main():
    print("Installing required packages...")
    
    packages = [
        'flask',
        'flask-cors'
    ]
    
    success_count = 0
    for package in packages:
        if install_package(package):
            success_count += 1
    
    print(f"\nInstallation complete: {success_count}/{len(packages)} packages installed")
    
    if success_count == len(packages):
        print("All packages installed! You can now run the backend.")
    else:
        print("Some packages failed to install. The minimal backend should still work.")

if __name__ == '__main__':
    main()