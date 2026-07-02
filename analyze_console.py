import re

base = r'D:\Docs\DigitalHumanTV\app\src\main\assets\js'

def analyze_file(filepath, label):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    console_refs = []
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if 'console.' in s and not s.startswith('//') and not s.startswith('*'):
            console_refs.append((i, s[:150]))
    
    print(f"\n=== {label}: {len(console_refs)} console references ===")
    for ln, txt in console_refs:
        print(f"  Line {ln}: {txt}")
    
    # Categorize
    secure_log_calls = sum(1 for _, t in console_refs if 'secureLog.' in t or '.apply(console' in t)
    direct_console = [(ln, t) for ln, t in console_refs if '.apply(console' not in t and 'secureLog.' not in t and 'console.log(' in t.lower() and 'secureLog' not in t]
    
    print(f"  secureLog wrapper calls: {secure_log_calls}")
    print(f"  Direct console calls: {len(direct_console)}")
    
    return len(direct_console) > 0

# Analyze chat-engine.js
has_issues = analyze_file(f'{base}/chat-engine.js', 'chat-engine.js')

# Analyze onboarding-wizard.js  
has_issues |= analyze_file(f'{base}/onboarding-wizard.js', 'onboarding-wizard.js')

# Analyze scene-config.js
has_issues |= analyze_file(f'{base}/scene-config.js', 'scene-config.js')

if has_issues:
    print("\n=> NEEDS CLEANUP: Direct console.log calls found")
else:
    print("\n=> ALL CLEAN")
