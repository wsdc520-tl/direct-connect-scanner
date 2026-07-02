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
import subprocess
import time
import sys

# 先停止现有的TMWebDriver master (PID 5636)
try:
    subprocess.run(['taskkill', '/F', '/PID', '5636'], capture_output=True, timeout=5)
    print("Killed existing TMWebDriver master (PID 5636)")
except:
    pass

time.sleep(2)

# 启动新的TMWebDriver master
sys.path.insert(0, '../..')
from TMWebDriver import TMWebDriver

print("Starting TMWebDriver master...")
master = TMWebDriver()
print(f"TMWebDriver started on port {master.port}")

# 等待连接就绪
time.sleep(3)

# 测试连接
try:
    tabs = master.get_tabs()
    print(f"Tabs found: {len(tabs)}")
    for tab in tabs:
        print(f"  - Tab: {tab['title'][:50]}... ({tab['url'][:50]}...)")
except Exception as e:
    print(f"Error getting tabs: {e}")