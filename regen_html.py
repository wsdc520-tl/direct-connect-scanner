"""Regenerate index.html with GP app data integrated"""
import json, re

# Load operators data
with open(r"C:\Users\H1380\Downloads\global_operators_web\operators_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

ops = data["operators"]

# Build RAW array with short keys including gp_app
raw_items = []
for o in ops:
    gp = o.get("gp_app", {})
    sub = o.get("subscribers", {})
    sub_data = {}
    if sub.get("m"): sub_data["m"] = sub["m"]
    if sub.get("b"): sub_data["b"] = sub["b"]
    if sub.get("5g"): sub_data["5g"] = sub["5g"]
    if sub.get("tv"): sub_data["tv"] = sub["tv"]
    if sub.get("f"): sub_data["f"] = sub["f"]
    
    item = {
        "n": o.get("name",""),
        "c": o.get("country",""),
        "r": o.get("region",""),
        "t": o.get("type",""),
        "rev": o.get("revenue_display",""),
        "sub": sub_data if sub_data else None,
        "kf": o.get("key_features",""),
        "shb": o.get("smart_home_brand",""),
        "shp": o.get("smart_home_products",""),
        "she": o.get("smart_home_ecosystem",""),
        "shu": o.get("smart_home_products_url",""),
        "web": o.get("website",""),
        "lat": o.get("lat",0),
        "lng": o.get("lng",0),
        # GP App fields - short keys
        "gpa": gp.get("gp_url",""),          # app GP URL
        "gpn": gp.get("app_name",""),         # app name
        "gpr": gp.get("gp_rating",""),        # rating
        "gpd": gp.get("gp_downloads",""),     # downloads
        "gpu": gp.get("gp_updated",""),       # updated date
        "gpv": gp.get("gp_developer",""),     # developer
        "gpm": gp.get("match_quality",""),    # match quality
    }
    raw_items.append(item)

raw_json = json.dumps(raw_items, ensure_ascii=False, indent=None)
# Minify slightly - remove extra spaces
raw_json = re.sub(r'(?<=[\[{,]) | (?=[\]},])', '', raw_json)

print(f"RAW items: {len(raw_items)}")
print(f"RAW JSON length: {len(raw_json)}")
# Count operators with GP data
has_gp = sum(1 for r in raw_items if r.get("gpa"))
has_rating = sum(1 for r in raw_items if r.get("gpr") and r["gpr"] not in ["","."])
print(f"With GP URL: {has_gp}, With valid rating: {has_rating}")

# Read current HTML
with open(r"C:\Users\H1380\Downloads\global_operators_web\index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Replace RAW data
raw_start = html.find('const RAW = [')
raw_end = html.find('];', raw_start) + 2
old_raw = html[raw_start:raw_end]
new_raw = f"const RAW = {raw_json};"
html = html[:raw_start] + new_raw + html[raw_end:]
print(f"Replaced RAW data")

# 2. Update operators map to include gp_app fields
old_map = """const operators = RAW.map(o => ({
 name: o.n, country: o.c, region: o.r, type: o.t,
 revenue_display: o.rev, subscribers: o.sub,
 key_features: o.kf,
 smart_home_brand: o.shb, smart_home_products: o.shp,
 smart_home_ecosystem: o.she, smart_home_products_url: o.shu,
 website: o.web, lat: o.lat, lng: o.lng
}));"""

new_map = """const operators = RAW.map(o => ({
 name: o.n, country: o.c, region: o.r, type: o.t,
 revenue_display: o.rev, subscribers: o.sub,
 key_features: o.kf,
 smart_home_brand: o.shb, smart_home_products: o.shp,
 smart_home_ecosystem: o.she, smart_home_products_url: o.shu,
 website: o.web, lat: o.lat, lng: o.lng,
 gp_app_url: o.gpa, gp_app_name: o.gpn, gp_rating: o.gpr,
 gp_downloads: o.gpd, gp_updated: o.gpu, gp_developer: o.gpv,
 gp_match_quality: o.gpm
}));"""

html = html.replace(old_map, new_map)
print(f"Updated operators map")

# 3. Add CSS for app info in cards and drawer
extra_css = """
.c-gp { font-size:11px; color:#94a3b8; margin-top:6px; line-height:1.4; }
.c-gp a { color:#60a5fa; text-decoration:none; }
.c-gp a:hover { text-decoration:underline; }
.c-gp-stars { color:#fbbf24; }
.d-gp { margin-top:8px; }
.d-gp-row { display:flex; align-items:center; gap:6px; font-size:13px; margin-bottom:4px; }
.d-gp-stars { color:#fbbf24; font-size:14px; }
.d-gp-badge { display:inline-block; padding:2px 6px; border-radius:4px; font-size:11px; font-weight:600; }
.d-gp-badge.high { background:#065f46; color:#6ee7b7; }
.d-gp-badge.medium { background:#78350f; color:#fcd34d; }
.d-gp-badge.none { background:#374151; color:#6b7280; }
"""

# Insert extra CSS before </style>
html = html.replace("</style>", extra_css + "\n</style>")
print(f"Added GP CSS styles")

# 4. Update renderCards to show app info on cards
# Find the card HTML generation and add app info after smart_home_brand
old_card_shb = """if (op.smart_home_brand && op.smart_home_brand !== 'N/A') {
  html += '<div class=\"c-sh-brand\">' + op.smart_home_brand + '</div>';"""
new_card_shb = """if (op.smart_home_brand && op.smart_home_brand !== 'N/A') {
  html += '<div class=\"c-sh-brand\">' + op.smart_home_brand + '</div>';
  if (op.gp_app_url) {
   html += '<div class=\"c-gp\">&#128241; <a href=\"' + op.gp_app_url + '\" target=\"_blank\">' + (op.gp_app_name || 'App') + '</a>';
   if (op.gp_rating && op.gp_rating !== '.') html += ' <span class=\"c-gp-stars\">&#9733;' + op.gp_rating + '</span>';
   if (op.gp_downloads) html += ' &middot; ' + op.gp_downloads;
   html += '</div>';
  }"""
html = html.replace(old_card_shb, new_card_shb)
print(f"Updated card rendering with GP app info")

# Also show GP info on cards that DON'T have smart_home_brand but DO have a GP app
old_card_no_sh = """} else if (op.smart_home_products && op.smart_home_products !== 'N/A') {"""
# Find the "No SH" card text
old_no_sh_text = """html += '<div class=\"c-sh\">N/A</div>';"""
new_no_sh_text = """html += '<div class=\"c-sh\">N/A</div>';
  if (op.gp_app_url) {
   html += '<div class=\"c-gp\">&#128241; <a href=\"' + op.gp_app_url + '\" target=\"_blank\">' + (op.gp_app_name || 'App') + '</a>';
   if (op.gp_rating && op.gp_rating !== '.') html += ' <span class=\"c-gp-stars\">&#9733;' + op.gp_rating + '</span>';
   if (op.gp_downloads) html += ' &middot; ' + op.gp_downloads;
   html += '</div>';
  }"""
html = html.replace(old_no_sh_text, new_no_sh_text)
print(f"Updated N/A card with GP app fallback")

# 5. Update openDrawer to show app section
old_drawer_links = """// Website
 html += '<div class=\"d-section\"><div class=\"d-section-title\">Links</div>';
 if (op.website) html += '<div class=\"d-row\"><span class=\"d-label\">Website</span><span class=\"d-value\"><a href=\"' + op.website + '\" target=\"_blank\">' + op.website.replace(/https?:\\/\\/,'').substring(0,35) + '</a></span></div>';
 html += '</div>';"""

new_drawer_links = """// Website & App
 html += '<div class=\"d-section\"><div class=\"d-section-title\">Links</div>';
 if (op.website) html += '<div class=\"d-row\"><span class=\"d-label\">Website</span><span class=\"d-value\"><a href=\"' + op.website + '\" target=\"_blank\">' + op.website.replace(/https?:\\/\\/,'').substring(0,35) + '</a></span></div>';
 html += '</div>';
 // GP App
 if (op.gp_app_url) {
  html += '<div class=\"d-section\"><div class=\"d-section-title\">&#128241; Google Play App</div>';
  html += '<div class=\"d-gp\"><div class=\"d-gp-row\"><span class=\"d-label\">App</span><span class=\"d-value\"><a href=\"' + op.gp_app_url + '\" target=\"_blank\">' + (op.gp_app_name || 'View on Play Store') + '</a></span></div>';
  if (op.gp_rating && op.gp_rating !== '.') html += '<div class=\"d-gp-row\"><span class=\"d-label\">Rating</span><span class=\"d-value\"><span class=\"d-gp-stars\">&#9733; ' + op.gp_rating + '</span></span></div>';
  if (op.gp_downloads) html += '<div class=\"d-gp-row\"><span class=\"d-label\">Downloads</span><span class=\"d-value\">' + op.gp_downloads + '</span></div>';
  if (op.gp_updated) html += '<div class=\"d-gp-row\"><span class=\"d-label\">Updated</span><span class=\"d-value\">' + op.gp_updated + '</span></div>';
  if (op.gp_developer) html += '<div class=\"d-gp-row\"><span class=\"d-label\">Developer</span><span class=\"d-value\">' + op.gp_developer + '</span></div>';
  if (op.gp_match_quality) {
   var mqLabel = op.gp_match_quality === 'high' ? 'High' : op.gp_match_quality === 'medium' ? 'Medium' : 'None';
   html += '<div class=\"d-gp-row\"><span class=\"d-label\">Match</span><span class=\"d-value\"><span class=\"d-gp-badge ' + op.gp_match_quality + '\">' + mqLabel + '</span></span></div>';
  }
  html += '</div></div>';
 } else {
  html += '<div class=\"d-section\"><div class=\"d-section-title\">&#128241; Google Play App</div><div style=\"color:#64748b;font-size:13px;\">No app found on Google Play</div></div>';
 }"""

html = html.replace(old_drawer_links, new_drawer_links)
print(f"Updated drawer with GP app section")

# 6. Add filter for GP app availability
# Update the filter SH section to also allow filtering by app
old_filter_html = '<option value="all">All Ecosystems</option>'
# Don't change filter, just add a sort option for "has app"

# 7. Add sort by GP downloads  
old_sort_end = """} else if (currentSort === 'shbrand') {
 indices.sort((a,b) => {
  const ha = operators[a].smart_home_brand && operators[a].smart_home_brand !== 'N/A' ? 1 : 0;
  const hb = operators[b].smart_home_brand && operators[b].smart_home_brand !== 'N/A' ? 1 : 0;
  if (hb !== ha) return hb - ha;
  return operators[a].smart_home_brand.localeCompare(operators[b].smart_home_brand);
 });"""

new_sort_end = """} else if (currentSort === 'gpapp') {
 indices.sort((a,b) => {
  const ha = operators[a].gp_app_url ? 1 : 0;
  const hb = operators[b].gp_app_url ? 1 : 0;
  if (hb !== ha) return hb - ha;
  const ra = operators[a].gp_rating && operators[a].gp_rating !== '.' ? parseFloat(operators[a].gp_rating) : 0;
  const rb = operators[b].gp_rating && operators[b].gp_rating !== '.' ? parseFloat(operators[b].gp_rating) : 0;
  return rb - ra;
 });
} else if (currentSort === 'shbrand') {
 indices.sort((a,b) => {
  const ha = operators[a].smart_home_brand && operators[a].smart_home_brand !== 'N/A' ? 1 : 0;
  const hb = operators[b].smart_home_brand && operators[b].smart_home_brand !== 'N/A' ? 1 : 0;
  if (hb !== ha) return hb - ha;
  return operators[a].smart_home_brand.localeCompare(operators[b].smart_home_brand);
 });"""

html = html.replace(old_sort_end, new_sort_end)
print(f"Added GP app sort option")

# Add sort button in HTML
old_sort_btn = '<button class="sort-btn" data-sort="shbrand">SH Brand</button>'
new_sort_btn = '<button class="sort-btn" data-sort="shbrand">SH Brand</button><button class="sort-btn" data-sort="gpapp">App &#9733;</button>'
html = html.replace(old_sort_btn, new_sort_btn)
print(f"Added App sort button")

# 8. Update stats to include GP app count  
old_stats = 'const shCount = operators.filter(o => o.smart_home_brand && o.smart_home_brand !== \'N/A\').length;'
new_stats = """const shCount = operators.filter(o => o.smart_home_brand && o.smart_home_brand !== 'N/A').length;
const gpCount = operators.filter(o => o.gp_app_url).length;
const gpHqCount = operators.filter(o => o.gp_match_quality === 'high').length;"""
html = html.replace(old_stats, new_stats)

# Update stats display
old_stats_disp = "document.getElementById('statSH').textContent = shCount;"
new_stats_disp = """document.getElementById('statSH').textContent = shCount;
document.getElementById('statGP').textContent = gpHqCount + '/' + gpCount;"""
html = html.replace(old_stats_disp, new_stats_disp)
print(f"Updated stats")

# Add GP stat in HTML header
old_stat_div = '<div class="stat"><span id="statSH">0</span><span>SH Brands</span></div>'
new_stat_div = '<div class="stat"><span id="statSH">0</span><span>SH Brands</span></div><div class="stat"><span id="statGP">0</span><span>GP Apps</span></div>'
html = html.replace(old_stat_div, new_stat_div)
print(f"Added GP stat display")

# Save
with open(r"C:\Users\H1380\Downloads\global_operators_web\index.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"\n✓ HTML updated successfully!")
print(f"New HTML size: {len(html)} bytes")
