"""
Fast Smart Home URL finder via mass HEAD/GET probing.
Strategy: For each carrier with broken URL, try 50+ common SH paths.
Uses async httpx for speed. Content-verification on 200 responses.
"""
import asyncio
import json
import re
import sys
import io
import time
from urllib.parse import urlparse, urljoin

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    import requests
    HAS_HTTPX = False

SH_PATHS = [
    # English - generic
    '/smart-home', '/smarthome', '/smart-home/', '/smarthome/',
    '/smart-living', '/smart-living/', '/smart-life', '/smart-life/',
    '/home-security', '/home-security/', '/home-automation', '/home-automation/',
    '/connected-home', '/connected-home/', '/digital-home', '/digital-home/',
    '/iot', '/iot/', '/iot-home', '/iot-hub',
    '/smart-devices', '/smart-devices/', '/smart-gadgets',
    # English - product specific
    '/smart-camera', '/smart-cam', '/smart-plug', '/smart-lock',
    '/security-camera', '/home-monitoring',
    # Product subpaths
    '/products/smart-home', '/en/smart-home', '/en/smarthome',
    '/residential/smart-home', '/consumer/smart-home',
    '/personal/smart-home', '/home/smart-home',
    '/services/smart-home', '/solutions/smart-home',
    '/internet/smart-home', '/broadband/smart-home',
    '/mobile/smart-home', '/5g/smart-home',
    '/family/smart-home', '/life/smart-home',
    '/casa-inteligente', '/maison-connectee',
    '/heimvernetzung', '/casa-connessa',
    # Chinese
    '/zh/smart-home', '/cn/smart-home',
    # Japanese
    '/jp/smart-home', '/service/smart-home',
    # Korean
    '/kr/smart-home',
    # Common brand patterns
    '/xsafe', '/giga', '/giga-smart', '/gigasmart',
    '/btv', '/homecam', '/smartcam',
    # Telco-specific
    '/telco/smart-home', '/telecom/smart-home',
    '/fiber/smart-home', '/wifi/smart-home',
]

SH_CONTENT_KEYWORDS = [
    'smart home', 'smarthome', 'smart-home', 'home automation',
    'connected home', 'smart living', 'smart life', 'digital home',
    'home security', 'smart device', 'smart camera', 'smart plug',
    'smart lock', 'iot hub', 'home monitor',
    # CJK
    '智能家居', '智慧家庭', 'スマートホーム', '스마트홈',
    'hogar inteligente', 'maison connectee', 'smart wohnen',
]

INPUT_FILE = "sh_need_google_search_v2.json"
OUTPUT_FILE = "sh_probed_results.json"
CONCURRENCY = 10
TIMEOUT = 8


def load_carriers():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        carriers = json.load(f)
    # Only process carriers with broken URLs (the ones we need to find)
    broken = [c for c in carriers if "broken" in c.get("old_url", "")]
    already_done = set()
    if __import__("os").path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            existing = json.load(f)
        already_done = {r["index"] for r in existing}
        print(f"Resuming: {len(already_done)} already done")
    return broken, already_done


async def probe_carrier(client, carrier):
    """Try all SH paths for one carrier, return first valid SH URL."""
    website = carrier.get("website", "")
    if not website or website in ["", "N/A"]:
        return {"index": carrier["index"], "name": carrier["name"],
                "brand": carrier["brand"], "found_url": None,
                "source": None, "status": "no_website"}

    if not website.startswith("http"):
        website = "https://" + website

    parsed = urlparse(website)
    base = f"{parsed.scheme}://{parsed.netloc}"

    found_urls = []

    # Try each path with HEAD first (fast), then GET if 200
    for path in SH_PATHS:
        url = base + path
        try:
            resp = await client.head(url, follow_redirects=True, timeout=TIMEOUT)
            status = resp.status_code
        except:
            continue

        if status == 200:
            # Verify content has SH keywords
            try:
                get_resp = await client.get(url, follow_redirects=True, timeout=TIMEOUT)
                if get_resp.status_code == 200:
                    content = get_resp.text.lower()[:5000]
                    if any(kw.lower() in content for kw in SH_CONTENT_KEYWORDS):
                        found_urls.append((url, "probe_content_match"))
                        break  # Found one, good enough
                    else:
                        # Still record it - might be SH page with different keywords
                        found_urls.append((url, "probe_no_keyword_match"))
            except:
                pass
        elif status in [301, 302, 307, 308]:
            # Redirect - follow and check
            try:
                loc = resp.headers.get("location", "")
                if loc:
                    if not loc.startswith("http"):
                        loc = urljoin(url, loc)
                    get_resp = await client.get(loc, follow_redirects=True, timeout=TIMEOUT)
                    if get_resp.status_code == 200:
                        content = get_resp.text.lower()[:5000]
                        if any(kw.lower() in content for kw in SH_CONTENT_KEYWORDS):
                            found_urls.append((loc, "probe_redirect_match"))
                            break
            except:
                pass

    if found_urls:
        # Prefer keyword-matched results
        best = [u for u, s in found_urls if "content_match" in s or "redirect_match" in s]
        url = best[0] if best else found_urls[0][0]
        source = best and "content_match" or "redirect_match" or "probe"
        return {"index": carrier["index"], "name": carrier["name"],
                "brand": carrier["brand"], "found_url": url,
                "source": "probe", "status": "found"}
    else:
        return {"index": carrier["index"], "name": carrier["name"],
                "brand": carrier["brand"], "found_url": None,
                "source": None, "status": "not_found"}


async def main():
    carriers, done = load_carriers()
    todo = [c for c in carriers if c["index"] not in done]
    print(f"Total broken-URL carriers: {len(carriers)}")
    print(f"Still to process: {len(todo)}")

    results = []
    if __import__("os").path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            results = json.load(f)

    found_count = sum(1 for r in results if r.get("found_url"))
    print(f"Already found: {found_count}")

    # Process in batches with concurrency
    BATCH = 20
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9",
    }

    for i in range(0, len(todo), BATCH):
        batch = todo[i:i+BATCH]
        print(f"\n--- Batch {i//BATCH+1} ({len(batch)} carriers) ---")

        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=TIMEOUT) as client:
            tasks = [probe_carrier(client, c) for c in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)

        for j, result in enumerate(batch_results):
            if isinstance(result, Exception):
                r = {"index": batch[j]["index"], "name": batch[j]["name"],
                     "brand": batch[j]["brand"], "found_url": None,
                     "source": None, "status": f"error: {str(result)[:80]}"}
            else:
                r = result
            results.append(r)
            if r.get("found_url"):
                found_count += 1
                print(f"  [OK] {r['name']} -> {r['found_url'][:80]}")
            else:
                print(f"  [--] {r['name']} - {r.get('status','')}")

        # Save checkpoint after each batch
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"  Progress: found={found_count}, total={len(results)}")

        await asyncio.sleep(1)  # Brief pause between batches

    # Final summary
    found = [r for r in results if r.get("found_url")]
    print(f"\n=== COMPLETE ===")
    print(f"Total probed: {len(results)}")
    print(f"Found SH URL: {len(found)}")
    print(f"Not found: {len(results) - len(found)}")


if __name__ == "__main__":
    asyncio.run(main())
