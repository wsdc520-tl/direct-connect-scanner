"""
Google search for carrier smart home URLs using requests (no Playwright).
Rate limited to 20rpm with checkpoint/resume support.
Uses Google search with realistic headers + cookie consent handling.
"""
import json, requests, re, time, os, sys
import urllib.parse
import urllib3
urllib3.disable_warnings()

# Config
INPUT_FILE = "sh_need_google_search_v2.json"
OUTPUT_FILE = "sh_google_search_results_v2.json"  # new file to avoid conflict
BATCH1_FILE = "sh_google_search_batch1.json"
RATE_LIMIT_RPM = 20
DELAY = 60.0 / RATE_LIMIT_RPM  # 3.0s

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)
# Set some cookies to avoid consent dialogs
SESSION.cookies.set("CONSENT", "PENDING+987", domain=".google.com")
SESSION.cookies.set("SOCS", "CAESHAgBEhJnd3NfMjAyMzA4MTUtMF9SQ2gEbmV0c3luYw", domain=".google.com")

def search_carrier(carrier):
    """Search Google for carrier's smart home URL, parse HTML results."""
    query = f'"{carrier["name"]}" "{carrier["brand"]}" smart home site'
    url = f"https://www.google.com/search?q={urllib.parse.quote(query)}&num=10&hl=en"
    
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
    
    for attempt in range(3):
        try:
            resp = SESSION.get(url, timeout=20, verify=False, allow_redirects=True)
            
            if resp.status_code == 429:
                result["error"] = f"HTTP 429 rate limited (attempt {attempt+1})"
                if attempt < 2:
                    time.sleep(30 * (attempt + 1))  # backoff: 30s, 60s
                    continue
                break
            
            if resp.status_code != 200:
                result["error"] = f"HTTP {resp.status_code}"
                if attempt < 2:
                    time.sleep(5)
                    continue
                break
            
            html = resp.text
            
            # Check for consent/captcha page
            if "consent" in html.lower()[:5000] and "search" not in html.lower()[:3000]:
                result["error"] = "Consent/captcha page detected"
                if attempt < 2:
                    time.sleep(10)
                    continue
                break
            
            # Parse organic results using regex
            # Google search results have <a href="/url?q=..."> or <a href="https://...">
            organic = []
            
            # Method 1: parse /url?q= links
            url_pattern = r'href="/url\?q=([^&"]+)&[^"]*"'
            title_pattern = r'<h3[^>]*class="[^"]*"[^>]*>(.*?)</h3>'
            
            # Try to find result blocks
            # Split by <div class="g"> to get individual results
            blocks = re.split(r'<div[^>]*class="[^"]*g[^"]*"[^>]*>', html)
            
            # More robust: find all <a> tags with href containing real URLs
            all_links = re.findall(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', html, re.DOTALL)
            
            skip_domains = ['google.com', 'youtube.com', 'facebook.com', 'wikipedia.org',
                           'play.google.com', 'apps.apple.com', 'linkedin.com', 'twitter.com',
                           'maps.google.com', 'support.google.com', 'accounts.google.com']
            
            seen_urls = set()
            for link_url, link_text in all_links:
                # Clean link text
                title = re.sub(r'<[^>]+>', '', link_text).strip()
                if not title or len(title) < 5:
                    continue
                if any(d in link_url for d in skip_domains):
                    continue
                if link_url in seen_urls:
                    continue
                seen_urls.add(link_url)
                organic.append({"url": link_url, "title": title})
                if len(organic) >= 8:
                    break
            
            # If Method 1 didn't work well, try url?q= pattern
            if len(organic) < 3:
                url_matches = re.findall(r'href="/url\?q=(https?://[^&"]+)&', html)
                for u in url_matches[:8]:
                    if u not in seen_urls and not any(d in u for d in skip_domains):
                        seen_urls.add(u)
                        organic.append({"url": u, "title": ""})
            
            result["organic_results"] = organic
            
            # Find best smart home match
            sh_keywords = ['smart home', 'smart living', 'home security', 'home automation',
                          'IoT home', 'home protect', 'home monitoring',
                          'home camera', 'home sensor', '智能家居', 'スマートホーム',
                          'smarthome', 'connected home']
            brand_lower = carrier["brand"].lower().split('(')[0].strip()
            
            for r in organic:
                title_lower = r.get("title", "").lower()
                url_lower = r.get("url", "").lower()
                if any(kw.lower() in title_lower or kw.lower() in url_lower for kw in sh_keywords):
                    result["found_url"] = r["url"]
                    result["found_title"] = r.get("title", "")
                    result["is_sh"] = True
                    break
                if brand_lower and brand_lower in title_lower:
                    result["found_url"] = r["url"]
                    result["found_title"] = r.get("title", "")
                    result["is_sh"] = True
                    break
            
            if not result["found_url"] and organic:
                for r in organic:
                    if r.get("title"):  # has title = more likely real result
                        result["found_url"] = r["url"]
                        result["found_title"] = r.get("title", "")
                        result["is_sh"] = False
                        result["note"] = "First organic result - needs verification"
                        break
            
            if not organic:
                result["note"] = "No organic results found"
            
            return result
            
        except Exception as e:
            err = str(e)[:150]
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            result["error"] = err
    
    return result


def main():
    # Load input
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        all_carriers = json.load(f)
    
    # Load already done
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
    print(f"Total: {len(all_carriers)}, Done: {len(done_indices)}, Remaining: {len(remaining)}")
    
    if not remaining:
        print("All done!")
        return
    
    for i, carrier in enumerate(remaining):
        if i > 0:
            # Strict rate limiting
            time.sleep(DELAY)
        
        name_safe = carrier['name'].encode('ascii', 'replace').decode('ascii')
        print(f"[{i+1}/{len(remaining)}] {name_safe}", end=" ", flush=True)
        
        result = search_carrier(carrier)
        results.append(result)
        
        url_str = (result.get('found_url') or 'NONE')[:60].encode('ascii', 'replace').decode('ascii')
        sh_str = "SH!" if result.get('is_sh') else ""
        err_str = f" ERR:{result['error'][:60]}" if result.get('error') else ""
        print(f"-> {url_str} {sh_str}{err_str}")
        
        # Checkpoint every 5 items
        if (i + 1) % 5 == 0:
            with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            sh_count = sum(1 for r in results if r.get('is_sh'))
            err_count = sum(1 for r in results if r.get('error'))
            print(f"  Checkpoint: {len(results)} results, sh={sh_count}, err={err_count}")
    
    # Final save
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    sh_count = sum(1 for r in results if r.get('is_sh'))
    url_count = sum(1 for r in results if r.get('found_url'))
    err_count = sum(1 for r in results if r.get('error'))
    print(f"\n=== COMPLETE ===")
    print(f"Total: {len(results)}, SH: {sh_count}, URL: {url_count}, Errors: {err_count}")


if __name__ == "__main__":
    main()
