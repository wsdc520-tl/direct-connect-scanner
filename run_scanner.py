import subprocess
result = subprocess.run(['python', 'direct_connect_scanner.py'], capture_output=True, text=True, timeout=60)
print(result.stdout)
print(result.stderr)
print("Return code:", result.returncode)
