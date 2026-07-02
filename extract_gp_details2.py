"""Extract Google Play app details (rating, downloads, updated) via requests+regex"""
import json, requests, re, time, sys
import urllib3
urllib3.disable_warnings()

# Load data
with open(r"D:\Docs\GenericAgent\temp\gp_app_search_results.json", "r", encoding="utf-8") as f:
    gp_results = json.load(f)

with open(r"D:\Docs\GenericAgent\temp\gp_app_details_progress.json", "r", encoding="utf-8") as f:
    progress = json.load(f)

# Build lookup of already processed items
processed = {r["name"]: r for r in progress}

# Get all high quality matches
hq = [r for r in gp_results if r.get("match_quality") == "high" and r.get("gp_url")]

# Find remaining + need-retry
remaining = [r for r in hq if r["name"] not in processed]
no_rating = [r for r in progress if not r.get("gp_rating") and not r.get("detail_error")]
retry_items = []
for r in no_rating:
    opp = [x for x in hq if x["name"] == r["name"]]
    if opp:
        retry_items.append(opp[0])

to_process = []
for r in remaining:
    to_process.append({"name": r["name"], "gp_url": r["gp_url"]})
for r in retry_items:
    to_process.append({"name": r["name"], "gp_url": r["gp_url"]})

# Deduplicate by name
seen = set()
unique = []
for item in to_process:
    if item["name"] not in seen:
        seen.add(item["name"])
        unique.append(item)
to_process = unique

print(f"HQ total: {len(hq)}")
print(f"Already processed: {len(processed)}")
print(f"Remaining: {len(remaining)}")
print(f"Need retry: {len(retry_items)}")
print(f"Total to process: {len(to_process)}")

# Setup session
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
})

def extract_gp_info(url):
    """Extract app info from GP detail page HTML"""
    try:
        resp = session.get(url, timeout=15, verify=False)
        resp.raise_for_status()
        html = resp.text
    except Exception as e:
        return {"error": str(e)[:100]}

    # App name from title
    title_m = re.search(r'<title[^>]*>([^<]+)</title>', html)
    app_name = title_m.group(1).replace(" - Apps on Google Play", "").strip() if title_m else ""

    # Rating: "rated 3.2 stars" or "4.1star" in search text
    rating_m = re.search(r'rated\s+([\d.]+)\s+stars?', html, re.I)
    if not rating_m:
        rating_m = re.search(r'([\d.]+)\s*star', html, re.I)
    if not rating_m:
        # Try itemprop
        rating_m = re.search(r'"starRating"[^>]*content="([\d.]+)"', html)
    if not rating_m:
        # Try aria-label
        rating_m = re.search(r'Rated\s+([\d.]+)\s+stars?', html, re.I)
    rating = rating_m.group(1) if rating_m else ""

    # Downloads: ClM7O">5M+</div> pattern
    dl_m = re.search(r'ClM7O">([^<]+)</div>\s*<div class="g1rdde">Downloads', html)
    if not dl_m:
        dl_m = re.search(r'ClM7O">([^<]+)</div>\s*<div[^>]*>Downloads', html)
    if not dl_m:
        # Fallback: look for number+ pattern near "Downloads" text
        dl_m = re.search(r'>([\d,.]+\s*[KMB]?\+?)</div>\s*<div[^>]*>Downloads', html)
    downloads = dl_m.group(1).strip() if dl_m else ""

    # Updated date
    up_m = re.search(r'g1rdde">Updated</div>\s*<div[^>]*>([^<]+)', html)
    if not up_m:
        up_m = re.search(r'Updated[^A-Z]*([A-Z][a-z]+ \d+,? \d{4})', html)
    updated = up_m.group(1).strip() if up_m else ""

    # Developer
    dev_m = re.search(r'Offered by</span>\s*<span[^>]*>([^<]+)', html)
    if not dev_m:
        dev_m = re.search(r'a href="[^"]*/store/apps/dev[^"]*"[^>]*>([^<]+)', html)
    developer = dev_m.group(1).strip() if dev_m else ""

    return {
        "app_name": app_name,
        "gp_rating": rating,
        "gp_downloads": downloads,
        "gp_updated": updated,
        "gp_developer": developer
    }

# Process in batches of 25
BATCH_SIZE = 25
all_new = []
total = len(to_process)

for i in range(0, total, BATCH_SIZE):
    batch = to_process[i:i+BATCH_SIZE]
    print(f"\n=== Batch {i//BATCH_SIZE+1}: {len(batch)} apps ===")
    
    for j, item in enumerate(batch):
        name = item["name"]
        url = item["gp_url"]
        print(f"  [{j+1}/{len(batch)}] {name}... ", end="", flush=True)
        
        info = extract_gp_info(url)
        result = {"name": name, "gp_url": url}
        result.update(info)
        all_new.append(result)
        
        has_rating = bool(info.get("gp_rating"))
        has_dl = bool(info.get("gp_downloads"))
        print(f"rating={info.get('gp_rating','')} dl={info.get('gp_downloads','')} up={info.get('gp_updated','')}")
        
        # Update progress file
        processed[name] = result
        with open(r"D:\Docs\GenericAgent\temp\gp_app_details_progress.json", "w", encoding="utf-8") as f:
            json.dump(list(processed.values()), f, ensure_ascii=False, indent=2)
        
        time.sleep(1)  # Be polite to GP
    
    rated = sum(1 for r in all_new if r.get("gp_rating"))
    print(f"  Batch rated: {rated}/{len(batch)}")

# Final save
with open(r"D:\Docs\GenericAgent\temp\gp_app_details.json", "w", encoding="utf-8") as f:
    json.dump(all_new, f, ensure_ascii=False, indent=2)

# Update final progress
with open(r"D:\Docs\GenericAgent\temp\gp_app_details_progress.json", "w", encoding="utf-8") as f:
    json.dump(list(processed.values()), f, ensure_ascii=False, indent=2)

total_rated = sum(1 for r in processed.values() if r.get("gp_rating"))
total_dl = sum(1 for r in processed.values() if r.get("gp_downloads"))
print(f"\n=== FINAL ===")
print(f"Total processed: {len(processed)}")
print(f"With rating: {total_rated}")
print(f"With downloads: {total_dl}")
