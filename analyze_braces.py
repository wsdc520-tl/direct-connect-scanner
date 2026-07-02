import sys

filepath = r"D:\Docs\DigitalHumanTV\app\src\main\java\com\digitalhuman\tv\MainActivity.kt"
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

depth = 0
max_depth = 0
problem_lines = []

for i, line in enumerate(lines, 1):
    opens = line.count('{')
    closes = line.count('}')
    depth += opens - closes
    
    if depth < 0:
        problem_lines.append((i, depth, line.rstrip()))
    
    if depth > max_depth:
        max_depth = depth

print(f"Total lines: {len(lines)}")
print(f"Max depth: {max_depth}")
print(f"Final depth: {depth}")

total_opens = sum(l.count('{') for l in lines)
total_closes = sum(l.count('}') for l in lines)
print(f"Open braces: {total_opens}")
print(f"Close braces: {total_closes}")

if problem_lines:
    print(f"\nNegative depth at {len(problem_lines)} locations:")
    for line_no, d, content in problem_lines[:5]:
        print(f"  L{line_no}: depth={d} -> {content[:80]}")
else:
    print("\nNo negative depth issues found")

# Show last 10 lines
print(f"\nLast 10 lines:")
for line in lines[-10:]:
    print(f"  {line.rstrip()}")
