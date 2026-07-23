import subprocess
import os
import sys

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Import and run build_android functions to sync assets and compile the APK
    print("=== Step 1: Syncing assets and building APK ===")
    sys.path.append(base_dir)
    try:
        import build_android
        build_android.sync_assets()
        build_android.build_apk()
        build_android.copy_apk()
    except Exception as e:
        print(f"Build process failed: {e}", file=sys.stderr)
        sys.exit(1)
    
    # 2. Locate ADB
    print("\n=== Step 2: Installing APK on connected device ===")
    adb_path = r"C:\Users\ASUS\AppData\Local\Android\Sdk\platform-tools\adb.exe"
    if not os.path.exists(adb_path):
        adb_path = "adb" # Fallback to system path if custom location not found
        
    apk_path = os.path.join(base_dir, "FocusEye-debug.apk")
    
    # Check if a device is connected
    try:
        devices_out = subprocess.run([adb_path, "devices"], capture_output=True, text=True, check=True).stdout
        print(devices_out)
        lines = [line.strip() for line in devices_out.splitlines() if line.strip() and not line.startswith("List of devices")]
        if not lines:
            print("WARNING: No connected Android devices detected. Please check your USB cable and enable USB debugging.", file=sys.stderr)
    except Exception as e:
        print(f"Notice: Could not query connected devices: {e}")
    
    # Install APK
    print(f"Installing {apk_path} on device...")
    try:
        subprocess.run([adb_path, "install", "-r", apk_path], check=True)
        print("APK Installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error: Installation failed: {e}", file=sys.stderr)
        print("Make sure USB debugging is enabled on your phone and the screen is unlocked.", file=sys.stderr)
        sys.exit(1)
        
    # 3. Launch MainActivity
    print("\n=== Step 3: Launching application on device ===")
    try:
        subprocess.run([
            adb_path, "shell", "am", "start", 
            "-n", "com.example.focuseye/com.example.focuseye.MainActivity"
        ], check=True)
        print("Application launched successfully on device!")
    except subprocess.CalledProcessError as e:
        print(f"Error: Failed to launch application on device: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
