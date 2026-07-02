#!/usr/bin/env python3
"""Fix all inline onclick handlers in index.html by migrating to addEventListener"""

import re

file_path = r"D:\Docs\DigitalHumanTV\app\src\main\assets\html\index.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

original_content = content

# 1. Fix role switcher buttons - add ids and remove onclick
# Host button
content = re.sub(
    r'(<button[^>]*?)onclick="ChatEngine\.switchRole\(\'host\'\)"([^>]*>)',
    r'\1 id="btn-host"\2',
    content
)

# Waiter button
content = re.sub(
    r'(<button[^>]*?)onclick="ChatEngine\.switchRole\(\'waiter\'\)"([^>]*>)',
    r'\1 id="btn-waiter"\2',
    content
)

# Customer button
content = re.sub(
    r'(<button[^>]*?)onclick="ChatEngine\.switchRole\(\'customer\'\)"([^>]*>)',
    r'\1 id="btn-customer"\2',
    content
)

# Manager button
content = re.sub(
    r'(<button[^>]*?)onclick="ChatEngine\.switchRole\(\'manager\'\)"([^>]*>)',
    r'\1 id="btn-manager"\2',
    content
)

# 2. Fix settings toggle buttons
# Open settings (true)
content = re.sub(
    r'(<button[^>]*?)onclick="toggleSettings\(true\)"([^>]*>)',
    r'\1 id="btn-open-settings"\2',
    content
)

# Close settings (false)
content = re.sub(
    r'(<button[^>]*?)onclick="toggleSettings\(false\)"([^>]*>)',
    r'\1 id="btn-close-settings"\2',
    content
)

# 3. Fix save settings button
content = re.sub(
    r'(<button[^>]*?)onclick="saveSettings\(\)"([^>]*>)',
    r'\1 id="btn-save-settings"\2',
    content
)

# 4. Fix API key visibility toggle
content = re.sub(
    r'(<button[^>]*?)onclick="document\.getElementById\(\'apiKey\'\)\.type=',
    r'\1 id="btn-toggle-apikey" onclick=""',
    content
)

# Need to handle the rest of the API key toggle onclick specially
# The pattern is: onclick="document.getElementById('apiKey').type='password'"
# We need to replace the entire onclick attribute
api_key_pattern = r'onclick="document\.getElementById\([\'"]apiKey[\'"]\)\.type=[\'"]password[\'"]"'
if re.search(api_key_pattern, content):
    content = re.sub(api_key_pattern, r'id="btn-toggle-apikey"', content)
    print("Fixed API key toggle button")

# 5. Fix onboarding dismiss button
# It already has id="onboarding-dismiss-btn", just remove onclick
onboard_pattern = r'(id="onboarding-dismiss-btn"[^>]*?)onclick="[^"]*"'
if re.search(onboard_pattern, content):
    content = re.sub(onboard_pattern, r'\1', content)
    print("Fixed onboarding dismiss button")

# 6. Fix role switcher hide button
# Pattern: onclick="document.getElementById('role-switcher').style.display='none'"
hide_pattern = r'onclick="document\.getElementById\([\'"]role-switcher[\'"]\)\.style\.display=[\'"]none[\'"]"'
if re.search(hide_pattern, content):
    content = re.sub(hide_pattern, r'id="btn-hide-role-switcher"', content)
    print("Fixed role switcher hide button")

# Now check if we still have any inline onclick left
remaining_onclick = re.findall(r'onclick="[^"]*"', content)
print(f"\nRemaining inline onclick: {len(remaining_onclick)}")
for oc in remaining_onclick[:10]:
    print(f"  - {oc[:80]}")

if remaining_onclick:
    print("\nWARNING: Still have inline onclick handlers! Need manual fix.")
else:
    print("\nAll inline onclick handlers removed!")

# Write back
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\nFile written successfully")
print(f"Original size: {len(original_content)} chars")
print(f"New size: {len(content)} chars")
