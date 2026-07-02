"""
Batch Google search for carrier smart home URLs - 20 RPM rate limited.
Uses Playwright headless to Google search each carrier's smart home brand.
Resumes from checkpoint, rate limited to ≤20 requests per minute.
"""
import asyncio
import json
import time
import os
import urllib.parse
from playwright.async_api import async_playwright

# Config
INPUT_FILE = "sh_need_google_search_v2.json"
OUTPUT_FILE = "sh_google_search_results.json"
BATCH1_FILE = "sh_google_search_batch1.json"
RATE_LIMIT_RPM = 20  # Reduced from 45 to 20
DELAY_BETWEEN_REQUESTS = 60.0 / RATE_LIMIT_RPM  # 3.0 seconds
MAX_RETRIES = 2
TIMEOUT_MS = 25000  # 25s page timeout

async def search_carrier(page, carrier):
    """Search Google for carrier's smart home URL and extract top organic results."""
    query = f'"{carrier["name"]}" "{carrier["brand"]}" smart home site'
    google_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}&num=10&hl=en"
    
    result = {
        "index": carrier["index"],
        "name": carrier["name"],
        "brand": carrier["brand"],
        "query": query,
        "found_url": None,
        "found_title": None,
        "is_sh": False,
        "organic_results": [],
        "error": None
    }
    
    for attempt in range(MAX_RETRIES + 1):
        try:
            await page.goto(google_url, timeout=TIMEOUT_MS, wait_until="domcontentloaded")
            await page.wait_for_selector('#search', timeout=10000)
            
            # Extract organic results
            items = await page.query_selector_all('div.g')
            organic = []
            for item in items[:5]:
                try:
                    link_el = await item.query_selector('a[href]')
                    title_el = await item.query_selector('h3')
                    if link_el and title_el:
                        href = await link_el.get_attribute('href')
                        title = await title_el.inner_text()
                        if href and title:
                            organic.append({"url": href, "title": title})
                except:
                    continue
            
            result["organic_results"] = organic
            
            skip_domains = ['google.com', 'youtube.com', 'facebook.com', 'wikipedia.org', 
                           'play.google.com', 'apps.apple.com', 'linkedin.com', 'twitter.com']
            sh_keywords = ['smart home', 'smart living', 'home security', 'home automation',
                          '_CONNECTED', 'IoT home', 'home protect', 'home monitoring',
                          'home camera', 'home sensor', '智能家居', 'スマートホーム']
            brand_lower = carrier["brand"].lower().split('(')[0].strip()
            
            for r in organic:
                url = r["url"]
                title_lower = r["title"].lower()
                if any(d in url for d in skip_domains):
                    continue
                if any(kw.lower() in title_lower for kw in sh_keywords) or brand_lower in title_lower:
                    result["found_url"] = url
                    result["found_title"] = r["title"]
                    result["is_sh"] = True
                    break
            
            if not result["found_url"] and organic:
                for r in organic:
                    if not any(d in r["url"] for d in skip_domains):
                        result["found_url"] = r["url"]
                        result["found_title"] = r["title"]
                        result["is_sh"] = False
                        result["note"] = "First organic result - needs verification"
                        break
            
            if not organic:
                result["note"] = "No organic results found"
            
            return result
            
        except Exception as e:
            err_msg = str(e)[:200]
            if attempt < MAX_RETRIES:
                await asyncio.sleep(3)  # longer wait between retries
                continue
            result["error"] = err_msg
    
    return result


async def main():
    # Load input data
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        all_carriers = json.load(f)
    
    # Load already done results
    done_indices = set()
    results = []
    
    if os.path.exists(BATCH1_FILE):
        with open(BATCH1_FILE, 'r', encoding='utf-8') as f:
            b1 = json.load(f)
        for item in b1:
            done_indices.add(item['index'])
            results.append(item)
    
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            prev = json.load(f)
        for item in prev:
            idx = item['index']
            if idx not in done_indices:
                done_indices.add(idx)
                results.append(item)
    
    remaining = [c for c in all_carriers if c['index'] not in done_indices]
    print(f"Total carriers: {len(all_carriers)}")
    print(f"Already done: {len(done_indices)}")
    print(f"Remaining: {len(remaining)}")
    
    if not remaining:
        print("All done!")
        return
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            locale="en-US"
        )
        page = await context.new_page()
        
        start_time = time.time()
        request_count = 0
        
        for i, carrier in enumerate(remaining):
            # Rate limiting: strict 3s minimum between requests
            if request_count > 0:
                elapsed = time.time() - start_time
                expected_time = request_count * DELAY_BETWEEN_REQUESTS
                if elapsed < expected_time:
                    await asyncio.sleep(expected_time - elapsed + 0.5)  # +0.5s safety margin
            
            name_safe = carrier['name'].encode('ascii', 'replace').decode('ascii')
            brand_safe = carrier['brand'].encode('ascii', 'replace').decode('ascii')
            print(f"[{i+1}/{len(remaining)}] Searching: {name_safe} - {brand_safe}")
            
            result = await search_carrier(page, carrier)
            results.append(result)
            request_count += 1
            
            found_url_safe = (result.get('found_url') or 'NONE').encode('ascii', 'replace').decode('ascii')
            print(f"  -> url: {found_url_safe}, is_sh: {result.get('is_sh')}")
            
            # Checkpoint every 5 items (more frequent saves)
            if (i + 1) % 5 == 0:
                with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                sh_count = sum(1 for r in results if r.get('is_sh'))
                err_count = sum(1 for r in results if r.get('error'))
                print(f"  -> Checkpoint ({len(results)} results, sh={sh_count}, err={err_count})")
        
        await browser.close()
    
    # Final save
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # Summary
    found_count = sum(1 for r in results if r.get('is_sh'))
    url_count = sum(1 for r in results if r.get('found_url'))
    error_count = sum(1 for r in results if r.get('error'))
    print(f"\n=== COMPLETE ===")
    print(f"Total: {len(results)}")
    print(f"With SH URL: {found_count}")
    print(f"With any URL: {url_count}")
    print(f"Errors: {error_count}")


if __name__ == "__main__":
    asyncio.run(main())
