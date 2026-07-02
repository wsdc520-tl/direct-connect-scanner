"""
Batch Google search for carrier smart home URLs.
Uses Playwright with stealth + real Chrome user profile to avoid detection.
Rate limited to ≤15rpm, with checkpoint/resume support.
"""
import asyncio
import json
import time
import os
import random
import urllib.parse
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

# Config
INPUT_FILE = "sh_need_google_search_v2.json"
OUTPUT_FILE = "sh_google_search_results_v2.json"
BATCH1_FILE = "sh_google_search_batch1.json"
PREV_FILE = "sh_google_search_results.json"  # previous failed run results (has errors)
RATE_LIMIT_RPM = 15  # very conservative to avoid rate limiting
DELAY_BETWEEN_REQUESTS = 60.0 / RATE_LIMIT_RPM  # 4s between requests
MAX_RETRIES = 2
TIMEOUT_MS = 25000  # 25s page timeout
CHECKPOINT_EVERY = 5  # save more frequently

# Chrome user data dir for persistent profile
CHROME_USER_DATA = os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data")


async def dismiss_consent(page):
    """Try to dismiss Google cookie/consent dialogs."""
    consent_selectors = [
        'button:has-text("Accept all")',
        'button:has-text("Accept")',
        'button:has-text("I agree")',
        'button:has-text("Reject all")',
        'button:has-text("Reject")',
        '[aria-label*="Accept"]',
        '[aria-label*="accept"]',
        'form[action="/consent"] button',
    ]
    for sel in consent_selectors:
        try:
            btn = page.locator(sel).first
            if await btn.is_visible(timeout=1000):
                await btn.click()
                await asyncio.sleep(1)
                return True
        except:
            continue
    return False


async def detect_captcha(page):
    """Check if we're hit by a captcha or block page."""
    page_content = await page.content()
    captcha_indicators = ['captcha', 'recaptcha', 'sorry', 'unusual traffic', 'abuse', 'blocked']
    lower_content = page_content[:3000].lower()
    for kw in captcha_indicators:
        if kw in lower_content:
            return True
    return False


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
            # Navigate with longer timeout
            await page.goto(google_url, timeout=TIMEOUT_MS, wait_until="domcontentloaded")
            
            # Dismiss consent dialogs
            await dismiss_consent(page)
            
            # Check for captcha
            if await detect_captcha(page):
                result["error"] = "CAPTCHA_detected"
                return result
            
            # Wait for search results - try multiple selectors
            found = False
            for selector in ['#search', '#rso', 'div.g', 'h3']:
                try:
                    await page.wait_for_selector(selector, timeout=8000)
                    found = True
                    break
                except:
                    continue
            
            if not found:
                # Maybe consent page or redirect
                await asyncio.sleep(2)
                # Try again after possible redirect
                for selector in ['#search', 'div.g', 'h3']:
                    try:
                        await page.wait_for_selector(selector, timeout=5000)
                        found = True
                        break
                    except:
                        continue
            
            if not found:
                result["error"] = "No search results selector found"
                return result
            
            # Extract organic results
            items = await page.query_selector_all('div.g')
            organic = []
            for item in items[:8]:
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
            
            # Find the best matching smart home URL
            skip_domains = ['google.com', 'youtube.com', 'facebook.com', 'wikipedia.org', 
                           'play.google.com', 'apps.apple.com', 'linkedin.com', 'twitter.com',
                           'x.com', 'instagram.com']
            sh_keywords = ['smart home', 'smart living', 'home security', 'home automation',
                          'connected home', 'IoT home', 'home protect', 'home monitoring',
                          'home camera', 'home sensor', '智能家居', 'スマートホーム',
                          'smarthome', 'smart-home']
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
                wait = random.uniform(3, 6)
                print(f"    Retry {attempt+1} after {wait:.1f}s: {err_msg[:80]}")
                await asyncio.sleep(wait)
                continue
            result["error"] = err_msg
    
    return result


async def main():
    # Load input data
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        all_carriers = json.load(f)
    
    # Collect already-done indices (skip error results from previous runs)
    done_indices = set()
    results = []
    
    # Load batch1 (5 results, all errors likely but keep them if they had data)
    if os.path.exists(BATCH1_FILE):
        with open(BATCH1_FILE, 'r', encoding='utf-8') as f:
            b1 = json.load(f)
        for item in b1:
            if item.get('found_url') or (item.get('is_sh') is not None and not item.get('error')):
                done_indices.add(item['index'])
                results.append(item)
            # Skip items that had only errors
    
    # Load previous main results - only count successful ones
    if os.path.exists(PREV_FILE):
        with open(PREV_FILE, 'r', encoding='utf-8') as f:
            prev = json.load(f)
        for item in prev:
            idx = item['index']
            if idx not in done_indices:
                if item.get('found_url') or (item.get('is_sh') is not None and not item.get('error')):
                    done_indices.add(idx)
                    results.append(item)
                # Skip error-only items - they need to be re-searched
    
    # Find remaining
    remaining = [c for c in all_carriers if c['index'] not in done_indices]
    print(f"Total carriers: {len(all_carriers)}")
    print(f"Already done (successful): {len(done_indices)}")
    print(f"Remaining: {len(remaining)}")
    
    if not remaining:
        print("All done!")
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        return
    
    async with async_playwright() as p:
        # Use real Chrome with user profile for cookies/session
        # Use persistent context to get real browser state
        context = await p.chromium.launch_persistent_context(
            user_data_dir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "_chrome_profile_sh"),
            headless=False,  # headed mode is less likely to be detected
            channel="chrome",  # use installed Chrome instead of Chromium
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--disable-infobars",
            ],
            ignore_default_args=["--enable-automation"],
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            locale="en-US",
        )
        
        page = context.pages[0] if context.pages else await context.new_page()
        await stealth_async(page)
        
        # First, navigate to Google to establish cookies/session
        print("Loading Google homepage to establish session...")
        try:
            await page.goto("https://www.google.com/", timeout=30000, wait_until="domcontentloaded")
            await dismiss_consent(page)
            await asyncio.sleep(2)
            print("Google session established.")
        except Exception as e:
            print(f"Warning: Could not load Google homepage: {e}")
        
        start_time = time.time()
        request_count = 0
        captcha_count = 0
        
        for i, carrier in enumerate(remaining):
            # Rate limiting with jitter
            if request_count > 0:
                base_delay = DELAY_BETWEEN_REQUESTS
                jitter = random.uniform(0.5, 2.5)  # add random jitter
                elapsed = time.time() - start_time
                expected_time = request_count * base_delay
                if elapsed < expected_time:
                    wait_time = expected_time - elapsed + jitter
                    await asyncio.sleep(wait_time)
                else:
                    await asyncio.sleep(jitter)
            
            print(f"[{i+1}/{len(remaining)}] Searching: {carrier['name']} - {carrier['brand']}")
            
            result = await search_carrier(page, carrier)
            results.append(result)
            done_indices.add(carrier['index'])
            request_count += 1
            
            # Check for captcha - pause if detected
            if result.get("error") == "CAPTCHA_detected":
                captcha_count += 1
                print(f"  ⚠️  CAPTCHA detected! Pausing 30s...")
                await asyncio.sleep(30)
                if captcha_count >= 3:
                    print("  ⛔ Too many CAPTCHAs, stopping to avoid blocking.")
                    break
            
            # Status
            found_count = sum(1 for r in results if r.get('is_sh'))
            url_count = sum(1 for r in results if r.get('found_url'))
            error_count = sum(1 for r in results if r.get('error'))
            print(f"  → url: {str(result.get('found_url', 'NONE'))[:60]}, is_sh: {result.get('is_sh')}, "
                  f"errors: {error_count}, SH_found: {found_count}, URLs: {url_count}/{len(results)}")
            
            # Checkpoint
            if (i + 1) % CHECKPOINT_EVERY == 0:
                with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                print(f"  → Checkpoint saved ({len(results)} results)")
        
        await context.close()
    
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
