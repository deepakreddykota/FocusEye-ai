import os
import shutil
import subprocess
import sys

def sync_assets():
    print("Syncing web assets to Android project assets...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, "android-app", "app", "src", "main", "assets")
    
    # Target files/dirs
    target_html = os.path.join(assets_dir, "index.html")
    target_css = os.path.join(assets_dir, "css")
    target_js = os.path.join(assets_dir, "js")
    
    # Sources
    src_html = os.path.join(base_dir, "frontend", "index.html")
    src_css = os.path.join(base_dir, "frontend", "css")
    src_js = os.path.join(base_dir, "frontend", "js")
    
    # Ensure assets dir exists
    os.makedirs(assets_dir, exist_ok=True)
    
    # Copy index.html
    if os.path.exists(src_html):
        shutil.copy2(src_html, target_html)
        print("Copied index.html to assets.")
    
    # Copy css folder
    if os.path.exists(target_css):
        shutil.rmtree(target_css)
    if os.path.exists(src_css):
        shutil.copytree(src_css, target_css)
        print("Copied css/ directory to assets.")
        
    # Copy js folder
    if os.path.exists(target_js):
        shutil.rmtree(target_js)
    if os.path.exists(src_js):
        shutil.copytree(src_js, target_js)
        print("Copied js/ directory to assets.")

def build_apk():
    print("Building Android application with Gradle...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    gradle_dir = os.path.join(base_dir, "android-app")
    
    # Check if Windows or Unix
    cmd = "gradlew.bat" if os.name == "nt" else "./gradlew"
    cmd_path = os.path.join(gradle_dir, cmd)
    
    print(f"Running command: {cmd} assembleDebug inside {gradle_dir}")
    try:
        # Use shell=True for windows .bat files
        result = subprocess.run([cmd_path, "assembleDebug"], cwd=gradle_dir, shell=True, check=True)
        print("Gradle build completed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error: Gradle build failed: {e}", file=sys.stderr)
        sys.exit(1)

def copy_apk():
    print("Copying built APK to root directory...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_apk = os.path.join(base_dir, "android-app", "app", "build", "outputs", "apk", "debug", "app-debug.apk")
    dest_apk = os.path.join(base_dir, "FocusEye-debug.apk")
    
    if os.path.exists(src_apk):
        shutil.copy2(src_apk, dest_apk)
        print(f"Successfully copied APK to {dest_apk}")
    else:
        print(f"Error: Compiled APK not found at {src_apk}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    sync_assets()
    build_apk()
    copy_apk()
    print("All tasks completed successfully!")
