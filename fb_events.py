# fb_events.py
import asyncio, json, time, random, argparse
from typing import Dict, List, Optional
from urllib.parse import quote_plus
from playwright.async_api import async_playwright

# --- from the article: start Playwright with stealth-ish settings ---
async def start_browser(headless: bool = False):
    """Start Playwright browser with realistic/stealth settings."""
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=headless,  # set True in CI
        args=[
            "--no-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--disable-web-security",
            "--disable-features=VizDisplayCompositor",
        ],
    )
    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"),
        locale="en-US",
        timezone_id="America/New_York",
        # Add extra headers to appear more legitimate
        extra_http_headers={
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        }
    )
    # small stealth tweak (as in the article)
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    """)
    page = await context.new_page()
    return pw, browser, context, page

# --- from the article: bypass the login modal for public pages ---
async def bypass_login_modal(page, retry_count=0):
    """Try to dismiss the login modal to view public content."""
    try:
        await page.wait_for_timeout(1000)
        
        # Try pressing ESC multiple times (most reliable method)
        for _ in range(3):
            try:
                await page.keyboard.press("Escape")
                await page.wait_for_timeout(300)
            except Exception:
                pass
        
        # Try clicking outside the modal (with short timeout)
        try:
            await page.click("body", position={"x": 50, "y": 50}, timeout=1000)
        except Exception:
            pass
        
        await page.wait_for_timeout(500)
        
        # Try to click close button if exists (with short timeout)
        close_selectors = [
            "div[aria-label='Close']",
            "div[role='button'][aria-label='Close']",
            "[aria-label*='Close']"
        ]
        
        for selector in close_selectors:
            try:
                close_btn = await page.query_selector(selector)
                if close_btn:
                    await close_btn.click(timeout=1000)
                    await page.wait_for_timeout(500)
                    break
            except Exception:
                continue
        
        # Final ESC press
        try:
            await page.keyboard.press("Escape")
        except Exception:
            pass
            
        await page.wait_for_timeout(500)
        return True
        
    except Exception as e:
        if retry_count < 1:
            print(f"Retrying login modal bypass...")
            return await bypass_login_modal(page, retry_count + 1)
        return False

# --- extract a single event card (article-style parsing) ---
async def extract_event_data(event_element) -> Optional[Dict]:
    """
    Parse a visible event card. The article parses the link text lines to get:
    - date (line 1), title (line 2), location (line 3), attendees (line 4)
    """
    try:
        # Try to find event link
        link = await event_element.query_selector("a[href*='/events/']")
        if not link:
            # If element itself is a link
            href = await event_element.get_attribute("href")
            if href and '/events/' in href:
                link = event_element
            else:
                return None
                
        event_url = await link.get_attribute("href")
        if not event_url:
            return None
            
        # Clean up URL (remove query params that aren't needed)
        if '?' in event_url:
            event_url = event_url.split('?')[0]
        
        link_text = await link.inner_text()
        lines = [ln.strip() for ln in link_text.strip().split("\n") if ln.strip()]

        # Try to parse structured data
        date = lines[0] if len(lines) > 0 else "No date"
        title = lines[1] if len(lines) > 1 else "No title"
        location = lines[2] if len(lines) > 2 else "No location"
        attendees = lines[3] if len(lines) > 3 else "Unknown"

        # Try multiple image selectors
        img = None
        img_selectors = [
            "img.x1rg5ohu.x5yr21d.xl1xv1r.xh8yej3",
            "img[src*='scontent']",
            "img[alt]",
            "img"
        ]
        for img_sel in img_selectors:
            img = await event_element.query_selector(img_sel)
            if img:
                break
                
        image_url = await img.get_attribute("src") if img else None

        return {
            "title": title,
            "date": date,
            "location": location,
            "attendees": attendees,
            "event_url": event_url,
            "image_url": image_url,
            "scraped_at": time.time(),
        }
    except Exception as e:
        print(f"Error extracting event data: {e}")
        return None

# --- scrape the Events page (optionally a search query) ---
async def scrape_facebook_events(page, query: Optional[str] = None, max_cards: int = 30) -> List[Dict]:
    """Scrape currently-visible event cards; optionally use Events search."""
    if query:
        url = f"https://www.facebook.com/events/search?q={quote_plus(query)}"
    else:
        url = "https://www.facebook.com/events"

    await page.goto(url, timeout=60000)
    await page.wait_for_load_state("networkidle")
    await bypass_login_modal(page)
    
    # Inject script to prevent modals from appearing
    await page.evaluate("""
        () => {
            // Periodically remove login modals
            setInterval(() => {
                try {
                    document.querySelectorAll('div[role="dialog"]').forEach(el => {
                        if (el.textContent.includes('Sign Up') || 
                            el.textContent.includes('Log In') || 
                            el.textContent.includes('Create')) {
                            el.remove();
                        }
                    });
                    document.body.style.overflow = 'auto';
                } catch(e) {}
            }, 2000);
        }
    """)

    # Wait a bit for content to load
    await page.wait_for_timeout(3000)
    
    # Try multiple selectors (Facebook changes classes frequently)
    card_selectors = [
        "div.x1xmf6yo.x2fvf9.x1e56ztr.xdwrcjd.x1j9u4d2.xqyf9gi.xbx0bkf.xgkj6nh.xokokum.x1m0d6it.x12zdd2p",
        "a[href*='/events/'][role='link']",
        "div[role='article']",
        "div[data-pagelet*='FeedUnit']",
    ]
    
    cards = []
    card_sel = None
    
    for selector in card_selectors:
        try:
            await page.wait_for_selector(selector, timeout=5000)
            cards = await page.query_selector_all(selector)
            if cards:
                card_sel = selector
                print(f"Found {len(cards)} elements with selector: {selector}")
                break
        except Exception as e:
            print(f"Selector '{selector}' not found, trying next...")
            continue
    
    if not cards:
        print("Warning: No event cards found with any selector. Taking screenshot...")
        await page.screenshot(path="debug_screenshot.png")
        print("Screenshot saved to debug_screenshot.png")
        return []

    # Pagination: Scroll to load more events until we reach max_cards or no new content
    events, seen = set(), set()
    previous_count = 0
    scroll_attempts = 0
    max_scroll_attempts = 50  # Prevent infinite scrolling
    no_new_content_count = 0
    max_no_new_content = 8  # Increased tolerance - stop if no new content after 8 scrolls
    
    print(f"Starting pagination to scrape up to {max_cards} events...")
    
    while len(events) < max_cards and scroll_attempts < max_scroll_attempts:
        # Dismiss login modal if it appears during scrolling
        try:
            # Check if login modal is visible (with timeout protection)
            modal_detected = False
            modal_selectors = [
                "div[role='dialog']",
                "div[aria-label*='Sign Up']",
                "div[aria-label*='Log In']",
            ]
            
            for modal_sel in modal_selectors:
                try:
                    modal = await page.query_selector(modal_sel)
                    if modal:
                        is_visible = await modal.is_visible()
                        if is_visible:
                            modal_detected = True
                            break
                except Exception:
                    continue
            
            if modal_detected:
                print("Login modal detected during scroll, dismissing...")
                # Aggressive modal dismissal
                try:
                    # Multiple ESC presses
                    for _ in range(5):
                        await page.keyboard.press("Escape")
                        await page.wait_for_timeout(200)
                    
                    # Click outside modal area
                    await page.mouse.click(50, 50)
                    await page.wait_for_timeout(300)
                    
                    # Try to close dialog elements
                    try:
                        await page.evaluate("""
                            () => {
                                // Remove all dialog elements
                                document.querySelectorAll('div[role="dialog"]').forEach(el => el.remove());
                                // Remove overlay/backdrop elements
                                document.querySelectorAll('[data-pagelet*="Modal"]').forEach(el => el.remove());
                                // Reset body overflow
                                document.body.style.overflow = 'auto';
                            }
                        """)
                    except Exception:
                        pass
                    
                    # Wait a bit longer after dismissing modal before continuing
                    await page.wait_for_timeout(1500)
                    
                    # Reset no_new_content counter when modal appears
                    # as it might have blocked content loading
                    if no_new_content_count > 0:
                        no_new_content_count = max(0, no_new_content_count - 2)
                        
                except Exception:
                    pass
        except Exception:
            pass
        
        # Get current cards
        cards = await page.query_selector_all(card_sel)
        
        # Extract data from cards
        for card in cards:
            if len(events) >= max_cards:
                break
            
            try:
                data = await extract_event_data(card)
                if not data:
                    continue
                    
                # dedupe by URL
                key = data.get("event_url")
                if key and key not in seen and key != "/events/":
                    events.add(key)
                    seen.add(key)
            except Exception as e:
                # Skip problematic cards
                continue
        
        current_count = len(events)
        print(f"Scroll {scroll_attempts + 1}: Found {current_count} unique events so far...")
        
        # Check if we got new content
        if current_count == previous_count:
            no_new_content_count += 1
            if no_new_content_count >= max_no_new_content:
                print(f"No new content after {max_no_new_content} scrolls. Stopping pagination.")
                break
        else:
            no_new_content_count = 0  # Reset counter if we got new content
        
        previous_count = current_count
        
        # Stop if we've reached our target
        if len(events) >= max_cards:
            print(f"Reached target of {max_cards} events!")
            break
        
        # Scroll down to load more (smooth scrolling to avoid detection)
        try:
            # Get current scroll position
            current_scroll = await page.evaluate("window.pageYOffset")
            # Scroll incrementally (more natural)
            scroll_distance = random.randint(800, 1200)
            await page.evaluate(f"window.scrollBy(0, {scroll_distance})")
            await page.wait_for_timeout(random.randint(2000, 3500))  # Randomized wait time
            
            # Occasionally scroll up a bit (human-like behavior)
            if scroll_attempts % 7 == 0 and scroll_attempts > 0:
                await page.evaluate("window.scrollBy(0, -300)")
                await page.wait_for_timeout(random.randint(800, 1200))
                await page.evaluate("window.scrollBy(0, 400)")
                await page.wait_for_timeout(random.randint(1000, 1500))
        except Exception as e:
            print(f"Scroll error: {e}")
            # Fallback scroll method
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
        
        scroll_attempts += 1
    
    # Now extract full data for all unique event URLs
    print(f"\nExtracting full data for {len(events)} events...")
    
    # Scroll back to top to ensure we capture all events
    await page.evaluate("window.scrollTo(0, 0)")
    await page.wait_for_timeout(2000)
    
    # Scroll through entire page again to collect all data
    final_events = []
    collected_urls = set()
    scroll_passes = 0
    max_passes = 10
    
    while len(final_events) < len(events) and scroll_passes < max_passes:
        cards = await page.query_selector_all(card_sel)
        
        for card in cards:
            if len(final_events) >= len(events):
                break
            
            try:
                data = await extract_event_data(card)
                if not data:
                    continue
                    
                key = data.get("event_url")
                if key and key in events and key not in collected_urls and key != "/events/":
                    final_events.append(data)
                    collected_urls.add(key)
            except Exception as e:
                continue
        
        # Scroll down incrementally to load all cards
        if len(final_events) < len(events):
            await page.evaluate("window.scrollBy(0, 1000)")
            await page.wait_for_timeout(1000)
            scroll_passes += 1
    
    print(f"Successfully extracted {len(final_events)} events with full data.")
    return final_events

# --- CLI wrapper ---
async def main():
    ap = argparse.ArgumentParser(description="Scrape Facebook Events (Playwright).")
    ap.add_argument("--query", help="Events search query, e.g. 'Lahore' or 'music Lahore'", default=None)
    ap.add_argument("--output", help="Write JSON to this file", default=None)
    ap.add_argument("--headless", action="store_true", help="Run browser headless")
    ap.add_argument("--max", type=int, default=100, help="Max event cards to parse")
    args = ap.parse_args()

    pw, browser, ctx, page = None, None, None, None
    try:
        pw, browser, ctx, page = await start_browser(headless=args.headless)
        print(f"Browser started successfully")
        
        results = await scrape_facebook_events(page, query=args.query, max_cards=args.max)
        print(f"Scraped {len(results)} events")
        
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump({"events": results}, f, ensure_ascii=False, indent=2)
            print(f"Wrote {len(results)} events -> {args.output}")
        else:
            # Print to console if no output file specified
            print(json.dumps({"events": results}, ensure_ascii=False, indent=2))
            
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up resources safely
        try:
            if ctx:
                await ctx.close()
        except Exception as e:
            print(f"Error closing context: {e}")
        
        try:
            if browser:
                await browser.close()
        except Exception as e:
            print(f"Error closing browser: {e}")
        
        try:
            if pw:
                await pw.stop()
        except Exception as e:
            print(f"Error stopping playwright: {e}")

if __name__ == "__main__":
    asyncio.run(main())
