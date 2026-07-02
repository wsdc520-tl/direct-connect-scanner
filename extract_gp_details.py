
import json, time, re
from playwright.sync_api import sync_playwright

with open(r"D:\Docs\GenericAgent\temp\gp_app_search_results.json", "r", encoding="utf-8") as f:
    gp_results = json.load(f)

hq = [r for r in gp_results if r.get("match_quality") == "high" and r.get("gp_url")]
print(f"Processing {len(hq)} high-quality apps for details")

def extract_details(page, url):
    page.goto(url, timeout=20000, wait_until="networkidle")
    time.sleep(2)
    details = page.evaluate("""() => {
        const getText = (sel) => {
            const el = document.querySelector(sel);
            return el ? el.textContent.trim() : "";
        };
        // App name
        const name = getText("h1 span, [itemprop='name']");
        // Rating
        const ratingEl = document.querySelector("[itemprop='starRating'] [aria-label], div[role='img'][aria-label*='star']");
        let rating = "";
        if (ratingEl) {
            const al = ratingEl.getAttribute("aria-label") || "";
            const m = al.match(/([\d.]+)\s*(star|stars|out)/i);
            if (m) rating = m[1];
            else rating = al.trim();
        }
        // Developer
        const devEl = document.querySelector("a[href*='/store/apps/dev'], [itemprop='author'] span, button[href*='/store/apps/dev']");
        const developer = devEl ? devEl.textContent.trim() : getText("div:has(>a[href*='/store/apps/dev'])");
        // Downloads & Updated - from info section
        let downloads = "", updated = "";
        const allText = document.body.innerText;
        // Find downloads
        const dm = allText.match(/([\d,.]+\s*[KMB]\+?|\d+\+?)\s*(downloads?|installs?)/i);
        if (dm) downloads = dm[0].trim();
        // Find updated date
        const um = allText.match(/updated\s*[:on]?\s*([A-Z][a-z]+ \d+,? \d+)/i);
        if (um) updated = um[1].trim();
        
        // Alternative: get from info table rows
        const rows = document.querySelectorAll("div[itemprop], tr[itemprop], .sM9Jme");
        for (const row of rows) {
            const txt = row.textContent || "";
            const dlm = txt.match(/([\d,.]+[KMB]?\+?)\s*(downloads?|installs?)/i);
            if (dlm && !downloads) downloads = dlm[0].trim();
            const ulm = txt.match(/updated\s*[:on]?\s*([A-Z][a-z]+ \d+,? \d+)/i);
            if (ulm && !updated) updated = ulm[1].trim();
        }
        
        return {"name": name, "rating": rating, "developer": developer, "downloads": downloads, "updated": updated};
    }""")
    return details

all_results = []
processed = 0
BATCH_SIZE = 20

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        viewport={"width": 1280, "height": 800}
    )
    page = context.new_page()
    
    for j, item in enumerate(hq):
        url = item["gp_url"]
        name = item.get("name", "")
        try:
            details = extract_details(page, url)
            item["gp_app_name"] = details.get("name", "")
            item["gp_rating"] = details.get("rating", "")
            item["gp_downloads"] = details.get("downloads", "")
            item["gp_updated"] = details.get("updated", "")
            item["gp_developer"] = details.get("developer", "")
            print(f"  [{j+1}] {name}: {details.get('name','?')[:30]} | r={details.get('rating','?')} | d={details.get('downloads','?')} | u={details.get('updated','?')}")
        except Exception as e:
            print(f"  [{j+1}] {name}: Error - {str(e)[:60]}")
            item["detail_error"] = str(e)[:100]
        
        all_results.append(item)
        processed += 1
        
        # Save progress every 20
        if processed % BATCH_SIZE == 0:
            with open(r"D:\Docs\GenericAgent\temp\gp_app_details_progress.json", "w", encoding="utf-8") as f:
                json.dump(all_results, f, ensure_ascii=False, indent=2)
            print(f"  --- Saved progress: {processed}/{len(hq)} ---")
            time.sleep(1)
    
    browser.close()

# Save final results
with open(r"D:\Docs\GenericAgent\temp\gp_app_details.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
found = sum(1 for r in all_results if r.get("gp_rating"))
print(f"\nDone: {found}/{len(all_results)} with details")
