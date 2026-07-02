"""Patch openDrawer with GP App section"""
import json

html_path = r"C:\Users\H1380\Downloads\global_operators_web\index.html"

with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# Find the drawer section after Smart Home ends, before website/general info ends
# From previous scan, the pattern is:
# Smart Home section ends with products_url, then drawer closes with innerHTML

# Strategy: find "Smart Home" section heading, then find the patterns after it
# and add GP App section before the closing </div> of the Smart Home section

# Alternative: add after the Smart Home section entirely
# From the scan output, we see:
#   html += '</div>';  (closes Smart Home section)
# Then either more sections or the drawer content assignment

# Let's find the exact pattern to replace
# The drawer HTML is built with "html +=" concatenation

# Find the Products Page section which is the last Smart Home item
target = "op.smart_home_products_url && op.smart_home_products_url !== 'N/A') {\r\n"
target += " html += '<div class=\"d-row\" style=\"margin-top:8px\"><span class=\"d-label\">Products Page</span>"

idx = html.find(target)
print(f"Products Page pattern: {'FOUND at ' + str(idx) if idx > 0 else 'NOT FOUND'}")

if idx > 0:
    # Read context after Products Page to find where to insert
    after = html[idx:idx+800]
    print(f"Context after Products Page:\n{after[:600]}")

# Try alternative: find the end of Smart Home section div
# Look for pattern: after products_url block, then closing of Smart Home section
smart_home_end_patterns = [
    # Pattern: end of SH section followed by empty line or next section
    "}\r\n  if (op.smart_home_products_url",
    "}\r\n  html += '</div>';",  # closes SH section div
]

for pat in smart_home_end_patterns:
    idx = html.find(pat, html.find("Smart Home"))
    if idx > 0:
        print(f"\nFound pattern '{pat[:50]}' at {idx}")
        ctx = html[idx:idx+200]
        print(f"Context: {ctx[:200]}")
