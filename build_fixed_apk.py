import os
import subprocess
import sys

base = r"D:\Docs\GenericAgent\temp\atv-digital-human"
jdk17 = r"C:\Program Files\Eclipse Adoptium\jdk-17.0.17.10-hotspot"
gradlew = os.path.join(base, "gradlew.bat")

env = os.environ.copy()
env['JAVA_HOME'] = jdk17
if 'Path' in env:
    env['Path'] = jdk17 + r"\bin;" + env['Path']
else:
    env['PATH'] = jdk17 + r"\bin;" + env.get('PATH', '')

print("=" * 60)
print("Building fixed APK with corrected build.gradle.kts...")
print("=" * 60)

try:
    result = subprocess.run(
        [gradlew, ":app:assembleRelease", "--no-daemon", "--console=plain", "-Pandroid.useAndroidX=true"],
        cwd=base,
        env=env,
        timeout=600
    )
    
    if result.returncode == 0:
        print("\n✅ BUILD SUCCESS!")
        
        # Find and report APK
        apk_dir = os.path.join(base, "app", "build", "outputs", "apk", "release")
        if os.path.exists(apk_dir):
            apk_files = [f for f in os.listdir(apk_dir) if f.endswith('.apk')]
            for apk_file in apk_files:
                apk_path = os.path.join(apk_dir, apk_file)
                apk_size = os.path.getsize(apk_path) / (1024 * 1024)
                print(f"✅ APK created: {apk_file} ({apk_size:.2f} MB)")
        
        # Commit success
        subprocess.run(["git", "add", "."], cwd=base, check=False)
        subprocess.run(
            ["git", "commit", "-m", "Fixed build.gradle.kts structure - removed duplicate release block, added signing"],
            cwd=base,
            check=False,
            capture_output=True
        )
        log_result = subprocess.run(
            ["git", "log", "--oneline", "-1"],
            cwd=base,
            capture_output=True,
            text=True
        )
        print(f"✅ Git commit: {log_result.stdout.strip()}")
    else:
        print("\n❌ BUILD FAILED")
        sys.exit(1)
        
except subprocess.TimeoutExpired:
    print("\n❌ Build timed out after 600 seconds")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Build failed with error: {str(e)}")
    sys.exit(1)
