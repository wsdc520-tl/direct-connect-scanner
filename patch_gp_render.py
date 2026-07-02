"""Patch renderCards and openDrawer with GP app info"""
import json

html_path = r"C:\Users\H1380\Downloads\global_operators_web\index.html"

with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

changes = 0

# 1. Patch renderCards - add GP app info after tags div
old_card_end = "'<div class=\"op-tags\">' + tags.join('') + '</div>';\n  cl.appendChild(card);"

new_card_end = (
    "'<div class=\"op-tags\">' + tags.join('') + '</div>' +\n"
    "  (op.gp_app_url ? '<div class=\"c-gp\">'"
    " + '<a href=\"'+op.gp_app_url+'\" target=\"_blank\" rel=\"noopener\">📱 '"
    " + (op.gp_app_name||'App') + '</a>'"
    " + (op.gp_rating ? ' · <span class=\"c-gp-stars\">⭐'+op.gp_rating+'</span>' : '')"
    " + (op.gp_downloads ? ' · 📥'+op.gp_downloads : '')"
    " + '</div>' : '')"
    ";\n  cl.appendChild(card);"
)

if old_card_end in html:
    html = html.replace(old_card_end, new_card_end)
    changes += 1
    print("1. Card GP info: ADDED")
else:
    print("1. Card GP info: NOT FOUND - searching...")
    # Try shorter match
    idx = html.find("tags.join('') + '</div>'")
    if idx > 0:
        print(f"   Found tags.join at {idx}: {repr(html[idx:idx+80])}")

# 2. Patch openDrawer - find the drawer HTML and add GP section
# First find what the drawer currently looks like
drawer_idx = html.find("function openDrawer")
if drawer_idx > 0:
    # Find the section after smart home in drawer
    # Look for where the drawer HTML content is built
    # Find "drawer-content" or the drawer body construction
    drawer_section = html[drawer_idx:drawer_idx+5000]
    
    # Look for smart_home section end in drawer to add GP after it
    # Try multiple patterns
    patterns_to_find = [
        # Pattern 1: after smart_home_products_url
        "op.smart_home_products_url",
        # Pattern 2: after ecosystem section
        "op.smart_home_ecosystem && op.smart_home_ecosystem !== 'N/A'",
        # Pattern 3: the website link section
        "op.website && op.website !== 'N/A'",
    ]
    
    for pat in patterns_to_find:
        idx = drawer_section.find(pat)
        if idx > 0:
            print(f"   Found drawer pattern '{pat}' at offset {idx}")
            # Show context
            ctx = drawer_section[idx:idx+300]
            print(f"   Context: {ctx[:200]}")

# Search for the exact drawer closing pattern
# The drawer likely ends with "'</div>';" or similar
drawer_close_patterns = [
    "drawerContent.innerHTML",
    "document.getElementById('drawerContent')",
]
for p in drawer_close_patterns:
    idx = html.find(p)
    if idx > 0:
        ctx = html[idx:idx+200]
        print(f"\n   Drawer content at {idx}: {ctx[:200]}")

# Let's just find by looking for the website link section and the drawer close
# Try to find the pattern in openDrawer where website is shown
web_in_drawer = html.find("op.website", drawer_idx if drawer_idx > 0 else 0)
if web_in_drawer > 0 and (drawer_idx < 0 or web_in_drawer > drawer_idx):
    ctx = html[web_in_drawer:web_in_drawer+500]
    print(f"\nDrawer website section: {ctx[:400]}")
    
    # Now find what comes after the website link - this is where we insert GP section
    # Look for the end of the website conditional block
    website_end = html.find("</a>'", web_in_drawer)
    if website_end > 0:
        after_website = html[website_end:website_end+200]
        print(f"\nAfter website link: {after_website[:200]}")

print(f"\nChanges so far: {changes}")

# 3. Save if card was patched
if changes > 0:
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Saved. HTML size: {len(html)}")
