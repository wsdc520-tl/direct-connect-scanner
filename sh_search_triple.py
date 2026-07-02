"""
Batch Smart Home URL finder - Triple pipeline:
A. Crawl carrier website homepage for SH keyword links
B. DuckDuckGo search for SH pages
C. Direct URL guessing (/smart-home, /smarthome, etc.)
With checkpoint/resume support.
"""
import requests
from bs4 import BeautifulSoup
import json
import re
import time
import random
from urllib.parse import urljoin, urlparse
import warnings
warnings.filterwarnings("ignore")

# Config
INPUT_FILE = "_test_20.json"
CHECKPOINT_FILE = "sh_search_results.json"
BATCH1_FILE = "sh_google_search_batch1.json"
MAX_RETRIES = 2
REQUEST_TIMEOUT = 15
DELAY_MIN = 1.5
DELAY_MAX = 3.5
DDG_DELAY_MIN = 3
DDG_DELAY_MAX = 5

SH_KEYWORDS = ['smart home', 'smarthome', 'smart-home', 'home security',
               'home automation', '智能家居', '智慧家庭', '스마트홈',
               'hogar inteligente', 'maison connectée', 'smart living',
               'connected home', 'iot platform', 'smart devices',
               'smart product', 'smart life', 'connected living',
               'home connect', 'smart control']

SH_URL_PATTERNS = ['/smart-home', '/smarthome', '/smart_home',
                   '/home-security', '/home-automation', '/smart-living',
                   '/connected-home', '/iot', '/smart-devices',
                   '/smart-product', '/smartlife', '/home-connect',
                   '/smart-control', '/product/smart', '/smarthome',
                   '/en/smart-home', '/en/smarthome', '/products/smart-home']

SH_BRAND_PATHS = []  # Will be filled per carrier from brand name

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 Edg/126.0.0.0",
]


def get_session():
    s = requests.Session()
    s.headers.update({
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })
    return s


def find_sh_links_on_page(session, url, carrier_name):
    """Method A: Crawl homepage and find SH-related links."""
    try:
        resp = session.get(url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        if resp.status_code != 200:
            return [], f"HTTP {resp.status_code}"

        soup = BeautifulSoup(resp.text, "lxml")
        found = []

        for a in soup.find_all("a", href=True):
            href = a["href"]
            text = a.get_text(strip=True).lower()
            full_url = urljoin(url, href)
            combined = (text + " " + href + " " + full_url).lower()

            url_match = any(p in combined for p in SH_URL_PATTERNS)
            text_match = any(kw in combined for kw in SH_KEYWORDS)

            if url_match or text_match:
                priority = 1 if url_match else 2
                found.append({
                    "url": full_url,
                    "text": a.get_text(strip=True)[:80],
                    "priority": priority,
                    "source": "crawl_url" if url_match else "crawl_text"
                })

        # Deduplicate
        seen = set()
        unique = []
        for u in sorted(found, key=lambda x: x["priority"]):
            if u["url"] not in seen:
                seen.add(u["url"])
                unique.append(u)
        return unique, None

    except Exception as e:
        return [], str(e)[:120]


def try_direct_urls(session, base_url):
    """Method C: Try common SH URL patterns directly."""
    domain = urlparse(base_url).netloc
    scheme = urlparse(base_url).scheme or "https"
    base = f"{scheme}://{domain}"
    found = []

    for path in SH_URL_PATTERNS:
        test_url = f"{base}{path}"
        try:
            r = session.get(test_url, timeout=8, allow_redirects=True)
            if r.status_code == 200 and len(r.text) > 500:
                # Verify it's actually a SH page
                combined = (r.text[:5000]).lower()
                if any(kw in combined for kw in SH_KEYWORDS[:8]):  # top keywords only
                    found.append({"url": r.url, "source": "direct_url", "path": path})
        except:
            pass

    return found


def ddg_search(carrier):
    """Method B: DuckDuckGo search for SH pages."""
    try:
        from duckduckgo_search import DDGS
        name = carrier["name"]
        brand = carrier["brand"]
        website = carrier.get("website", "")
        domain = website.replace("https://", "").replace("http://", "").split("/")[0] if website and website not in ["", "N/A"] else ""

        queries = [
            f'{brand} smart home official',
            f'{name} {brand} smart home',
        ]
        if domain:
            queries.append(f'site:{domain} smart home')
            queries.append(f'site:{domain} home automation')

        all_results = []
        with DDGS() as ddgs:
            for q in queries:
                try:
                    results = list(ddgs.text(q, max_results=8))
                    for r in results:
                        href = r['href']
                        title = r['title']
                        combined = (title + " " + href).lower()
                        is_sh = any(kw in combined for kw in SH_KEYWORDS)
                        is_domain = domain in href if domain else False
                        if is_sh or is_domain:
                            all_results.append({
                                "url": href,
                                "title": title,
                                "is_sh": is_sh,
                                "source": "ddg_sh" if is_sh else "ddg_domain"
                            })
                    time.sleep(random.uniform(1, 2))
                except:
                    pass

        # Deduplicate by URL
        seen = set()
        unique = []
        for r in sorted(all_results, key=lambda x: 0 if x["is_sh"] else 1):
            if r["url"] not in seen:
                seen.add(r["url"])
                unique.append(r)
        return unique, None

    except Exception as e:
        return [], str(e)[:120]


def process_carrier(session, carrier):
    """Process one carrier through all three methods."""
    result = {
        "index": carrier["index"],
        "name": carrier["name"],
        "brand": carrier["brand"],
        "country": carrier.get("country", ""),
        "website": carrier.get("website", ""),
        "found_url": None,
        "source": None,
        "status": "not_found"
    }

    website = carrier.get("website", "")
    if not website or website in ["", "N/A", "N/A (broken)"]:
        # Only DDG available
        ddg_results, err = ddg_search(carrier)
        if ddg_results:
            best = ddg_results[0]
            result["found_url"] = best["url"]
            result["source"] = best["source"]
            result["status"] = "found_ddg"
        else:
            result["status"] = "no_website"
            result["error"] = "No website available"
        return result

    # Normalize
    if not website.startswith("http"):
        website = "https://" + website

    # Method A: Crawl homepage
    crawl_results, crawl_err = find_sh_links_on_page(session, website, carrier["name"])
    if crawl_results:
        best = crawl_results[0]
        result["found_url"] = best["url"]
        result["source"] = best["source"]
        result["status"] = "found_crawl"
        result["crawl_match_text"] = best.get("text", "")
        return result

    # Method C: Direct URL guessing
    direct_results = try_direct_urls(session, website)
    if direct_results:
        best = direct_results[0]
        result["found_url"] = best["url"]
        result["source"] = best["source"]
        result["status"] = "found_direct"
        return result

    # Method B: DDG search (slower, used as fallback)
    ddg_results, ddg_err = ddg_search(carrier)
    if ddg_results:
        best = ddg_results[0]
        result["found_url"] = best["url"]
        result["source"] = best["source"]
        result["status"] = "found_ddg"
        return result

    result["status"] = "not_found_any"
    result["error"] = f"crawl: {crawl_err or 'no match'}, ddg: {ddg_err or 'no match'}"
    return result


def load_checkpoint():
    """Load existing results for resume support."""
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {item["index"]: item for item in data}
    # Also check batch1 file from earlier attempt
    if os.path.exists(BATCH1_FILE):
        with open(BATCH1_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        results = {}
        for item in data:
            if item.get("is_sh") and item.get("found_url"):
                results[item["index"]] = {
                    "index": item["index"],
                    "name": item["name"],
                    "brand": item.get("brand", ""),
                    "found_url": item["found_url"],
                    "source": "batch1",
                    "status": "found_batch1"
                }
        return results
    return {}


def save_checkpoint(results):
    """Save results to checkpoint file."""
    data = sorted(results.values(), key=lambda x: x["index"])
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


import os
import sys
import io

# Fix Windows GBK encoding issue
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        carriers = json.load(f)

    print(f"Total carriers to process: {len(carriers)}")

    # Load checkpoint
    done = load_checkpoint()
    print(f"Already completed: {len(done)}")

    session = get_session()
    processed = 0
    found_count = 0

    for i, carrier in enumerate(carriers):
        idx = carrier["index"]

        # Skip if already done
        if idx in done:
            continue

        name = carrier["name"]
        brand = carrier["brand"]
        print(f"\n[{i+1}/{len(carriers)}] {name} ({brand})...", end=" ", flush=True)

        result = process_carrier(session, carrier)
        done[idx] = result

        if result["found_url"]:
            found_count += 1
            print(f"✅ {result['source']} -> {result['found_url'][:70]}", flush=True)
        else:
            print(f"❌ {result['status']}", flush=True)

        processed += 1

        # Save checkpoint every 10 items
        if processed % 10 == 0:
            save_checkpoint(done)
            print(f"  [Checkpoint saved: {len(done)}/{len(carriers)}]", flush=True)

        # Delay: longer for DDG searches
        if "ddg" in (result.get("source") or ""):
            time.sleep(random.uniform(DDG_DELAY_MIN, DDG_DELAY_MAX))
        else:
            time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

    # Final save
    save_checkpoint(done)

    # Summary
    all_results = sorted(done.values(), key=lambda x: x["index"])
    found = sum(1 for r in all_results if r.get("found_url"))
    by_source = {}
    for r in all_results:
        s = r.get("source", "none")
        by_source[s] = by_source.get(s, 0) + 1

    print(f"\n=== COMPLETE ===")
    print(f"Total: {len(all_results)}")
    print(f"Found SH URL: {found}")
    print(f"Not found: {len(all_results) - found}")
    print(f"By source: {by_source}")


if __name__ == "__main__":
    main()
