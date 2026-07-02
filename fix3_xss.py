import sys
kt_path = r'D:\Docs\DigitalHumanTV\app\src\main\java\com\digitalhuman\tv\MainActivity.kt'
with open(kt_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Replace lines 167-172 (0-indexed: 166-171) with new sanitize block
# Line 167 (idx 166): "            // Sanitize message to prevent XSS\n"
# Line 168 (idx 167): "            val sanitized = message\n"
# Line 169 (idx 168): '                .replace("&", "&")\n'
# Line 170 (idx 169): '                .replace("<", "<")\n'
# Line 171 (idx 170): '                .replace(">", ">")\n'
# Line 172 (idx 171): '                .replace("\\"", """)\n'

new_lines = [
    '            // Sanitize to prevent XSS when injecting into JS string\n',
    '            val sanitized = message\n',
    "                .replace('\\\\', '\\\\\\\\')  // escape backslashes first\n",
    "                .replace(\"'\", \"\\\\'\")  // escape single quotes for JS string literal\n",
    '                .replace("&", "&")\n',
    '                .replace("<", "<")\n',
    '                .replace(">", ">")\n',
    '                .replace("\\"", """)\n',
]

# Verify old lines match expectation
expected = [
    '            // Sanitize message to prevent XSS\n',
    '            val sanitized = message\n',
]
ok = True
for i, exp in enumerate(expected):
    idx = 166 + i
    if lines[idx].rstrip('\r\n') != exp.rstrip('\r\n'):
        print(f"MISMATCH at line {idx+1}: expected {exp!r}, got {lines[idx]!r}")
        ok = False

if not ok:
    print("ABORT: line content mismatch")
    sys.exit(1)

# Replace 6 lines (166-171) with 8 new lines
lines[166:172] = new_lines

with open(kt_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
print("OK: Fix 3 XSS - sanitize block updated with backslash + single-quote escaping")
