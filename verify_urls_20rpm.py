"""
Verify smart home URLs - resumes from checkpoint, rate limited to 20 rpm.
Uses requests to check URL status, title, and smart-home indicators.
"""
import json, requests, re, time, sys
import urllib3
urllib3.disable_warnings()

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}

# Smart home keywords
SH_KEYWORDS = [
    "smart home", "smarthome", "smart living", "home automation",
    "home security", "iot", "smart device", "smart connect",
    "connected home", "home monitor", "smart alarm", "智能家居"
]

def check_url(url, timeout=15):
    """Check a URL: follow redirects, get status, title, content sample."""
    result = {"status": "", "redirect_url": "", "title": "", "content_sample": "", "error": ""}
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout, verify=False, allow_redirects=True)
        result["status"] = f"http_{resp.status_code}"
        result["redirect_url"] = resp.url if resp.url != url else ""
        # Extract title
        m = re.search(r"<title[^>]*>(.*?)</title>", resp.text[:5000], re.IGNORECASE | re.DOTALL)
        if m:
            result["title"] = m.group(1).strip()[:200]
        # Content sample (first 500 chars of text)
        text = re.sub(r"<[^>]+>", " ", resp.text[:3000])
        text = re.sub(r"\s+", " ", text).strip()
        result["content_sample"] = text[:500]
    except requests.exceptions.SSLError:
        result["error"] = "ssl_error"
    except requests.exceptions.Timeout:
        result["error"] = "timeout"
    except requests.exceptions.ConnectionError as e:
        result["error"] = f"connection_error: {str(e)[:100]}"
    except Exception as e:
        result["error"] = f"error: {str(e)[:100]}"
    return result

def is_smart_home(result, brand=""):
    """Determine if the page is smart-home related."""
    text = (result.get("title", "") + " " + result.get("content_sample", "")).lower()
    brand_lc = brand.lower()
    # Check if brand name appears in content
    brand_mentioned = False
    if brand_lc:
        for part in brand_lc.split():
            if len(part) > 3 and part in text:
                brand_mentioned = True
                break
    # Check keywords
    keyword_hit = any(kw in text for kw in SH_KEYWORDS)
    return keyword_hit or brand_mentioned

def main():
    # Load data
    with open("sh_urls_to_verify.json", "r", encoding="utf-8") as f:
        all_urls = json.load(f)
    with open("sh_url_verify_results.json", "r", encoding="utf-8") as f:
        results = json.load(f)

    # Build completed index set
    done = {r["index"] for r in results if "index" in r}
    remaining = [item for item in all_urls if item["index"] not in done]

    print(f"Total URLs: {len(all_urls)}, Already verified: {len(done)}, Remaining: {len(remaining)}")

    if not remaining:
        print("Nothing to do!")
        return

    # Rate limit: 20 rpm → 3 seconds between requests
    DELAY = 3.0

    for i, item in enumerate(remaining):
        idx = item["index"]
        url = item["url"]
        name = item["name"]
        brand = item.get("brand", "")
        print(f"[{i+1}/{len(remaining)}] idx={idx} {name} -> {url}")

        url_result = check_url(url)
        sh_flag = is_smart_home(url_result, brand)

        record = {
            "index": idx,
            "name": name,
            "brand": brand,
            "url": url,
            "status": url_result["status"],
            "is_smart_home": sh_flag,
            "title": url_result["title"],
            "redirect_url": url_result["redirect_url"],
            "error": url_result["error"],
            "content_sample": url_result["content_sample"]
        }
        results.append(record)

        # Save checkpoint every item
        with open("sh_url_verify_results.json", "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        t_safe = url_result['title'][:60].encode('ascii', 'replace').decode('ascii')
        print(f"  status={url_result['status']}, is_sh={sh_flag}, title={t_safe}")

        # Rate limit
        if i < len(remaining) - 1:
            time.sleep(DELAY)

    # Summary
    total = len(results)
    sh_count = sum(1 for r in results if r.get("is_smart_home"))
    err_count = sum(1 for r in results if r.get("error"))
    print(f"\n=== COMPLETE ===")
    print(f"Total verified: {total}")
    print(f"Smart home: {sh_count}")
    print(f"Errors: {err_count}")

if __name__ == "__main__":
    main()
