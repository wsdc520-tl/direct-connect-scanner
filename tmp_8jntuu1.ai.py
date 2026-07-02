import sys, os, json, re, time, subprocess
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'memory'))
_r = subprocess.run
def _d(b):
    if not b: return ''
    if isinstance(b, str): return b
    try: return b.decode()
    except: return b.decode('gbk', 'replace')
def _run(*a, **k):
    t = k.pop('text', 0) | k.pop('universal_newlines', 0)
    enc = k.pop('encoding', None)
    k.pop('errors', None)
    if enc: t = 1
    if t and isinstance(k.get('input'), str):
        k['input'] = k['input'].encode()
    r = _r(*a, **k)
    if t:
        if r.stdout is not None: r.stdout = _d(r.stdout)
        if r.stderr is not None: r.stderr = _d(r.stderr)
    return r
subprocess.run = _run
_Pi = subprocess.Popen.__init__
def _pinit(self, *a, **k):
    if os.name == 'nt': k['creationflags'] = (k.get('creationflags') or 0) | 0x08000000
    _Pi(self, *a, **k)
subprocess.Popen.__init__ = _pinit
sys.excepthook = lambda t, v, tb: (sys.__excepthook__(t, v, tb), print(f"\n[Agent Hint]: NO GUESSING! You MUST probe first. If missing common package, pip.")) if issubclass(t, (ImportError, AttributeError)) else sys.__excepthook__(t, v, tb)
# The extension connects to ws://127.0.0.1:18765
# We have two tmWebDriver instances running on port 18765 (PIDs 15972 and 17596)
# Let's kill both and restart a single clean instance

import subprocess
import time

# Kill both tmWebDriver processes
print("Killing tmWebDriver processes...")
subprocess.run(['taskkill', '/F', '/PID', '15972'], capture_output=True)
subprocess.run(['taskkill', '/F', '/PID', '17596'], capture_output=True)

# Wait for them to die
time.sleep(3)

# Verify they're dead
result = subprocess.run(['tasklist', '/FI', 'PID eq 15972'], capture_output=True, text=True)
print(f"PID 15972 still running: {'python.exe' in result.stdout}")

result = subprocess.run(['tasklist', '/FI', 'PID eq 17596'], capture_output=True, text=True)
print(f"PID 17596 still running: {'python.exe' in result.stdout}")

# Now restart tmWebDriver master
print("\nStarting new tmWebDriver master...")
import sys
sys.path.insert(0, '../')
from TMWebDriver import TMWebDriver

# Start in background
subprocess.Popen([sys.executable, '-c', 'from TMWebDriver import TMWebDriver; TMWebDriver()'], 
                 cwd='../', creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

# Wait for it to start
time.sleep(5)

# Check if it's listening
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('127.0.0.1', 18765))
sock.close()

if result == 0:
    print("Port 18765 is now listening")
    
    # Try to connect
    import websocket
    try:
        ws = websocket.create_connection("ws://127.0.0.1:18765", timeout=5)
        print("Successfully connected to tmWebDriver WebSocket")
        
        # Send a test command
        ws.send('{"cmd": "tabs"}')
        result = ws.recv()
        print(f"Tabs result: {result}")
        
        ws.close()
    except Exception as e:
        print(f"WebSocket connection failed: {e}")
else:
    print("Port 18765 is NOT listening")