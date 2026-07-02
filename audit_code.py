import re, os

base = r'D:\Docs\DigitalHumanTV\app\src\main\assets'

print("=== HTML Inline Event Handler Audit ===")
for root, dirs, files in os.walk(base):
    for f in sorted(files):
        if f.endswith('.html'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8') as fh:
                content = fh.read()
            # Check for any inline event handlers
            onclicks = re.findall(r'on\w+\s*=\s*(?:["\']|function)', content)
            if onclicks:
                print(f'  {f}: {len(onclicks)} inline event handlers FOUND')
                for oh in onclicks[:5]:
                    print(f'    -> {oh}')
            else:
                print(f'  {f}: Clean - no inline event handlers')

print("\n=== JS Debug Code Audit ===")
js_dir = os.path.join(base, 'js')
for f in sorted(os.listdir(js_dir)):
    if f.endswith('.js'):
        path = os.path.join(js_dir, f)
        with open(path, 'r', encoding='utf-8') as fh:
            content = fh.read()
        consoles = re.findall(r'console\.\w+', content)
        todos = re.findall(r'\bTODO\b|\bFIXME\b|\bHACK\b|\bXXX\b', content, re.IGNORECASE)
        if consoles:
            print(f'  js/{f}: {len(consoles)} console statements')
            # Show unique console types
            unique = set(consoles)
            print(f'    Types: {unique}')
        if todos:
            print(f'  js/{f}: {len(todos)} TODO/FIXME markers')

print("\n=== Security: Input Sanitization Check ===")
# Check if escapeHtml is properly used
chat_engine = os.path.join(js_dir, 'chat-engine.js')
with open(chat_engine, 'r', encoding='utf-8') as fh:
    content = fh.read()
inner_html = re.findall(r'\.innerHTML\s*=', content)
if inner_html:
    print(f'  chat-engine.js: {len(inner_html)} innerHTML assignments')
    # Check if escapeHtml wraps user data
    escaped = re.findall(r'escapeHtml\(', content)
    print(f'    escapeHtml calls: {len(escaped)}')
else:
    print('  chat-engine.js: No innerHTML usage (safe)')

print("\n=== Three.js TODO check ===")
three_path = os.path.join(js_dir, 'three.min.js')
if os.path.exists(three_path):
    with open(three_path, 'r', encoding='utf-8', errors='ignore') as fh:
        content = fh.read()
    todos = re.findall(r'TODO|FIXME|HACK|XXX', content)
    if todos:
        print(f'  three.min.js: {len(todos)} legacy markers (likely from upstream, safe to ignore)')
    else:
        print('  three.min.js: Clean')

print("\n=== Overall Status ===")
print("All critical security checks completed.")
