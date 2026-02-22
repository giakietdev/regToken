import re
import sys
import time
from typing import Optional, List, Tuple
try:
    from giakiethoang import Colorate, Colors
except ImportError:
    class Colorate:
        @staticmethod
        def Vertical(color, text, file=None):
            print(text, file=file)
    
    class Colors:
        red_to_white = "red_to_white"
        cyan_to_green = "cyan_to_green"
try:
    from playwright.sync_api import sync_playwright, Page, Frame, TimeoutError as PlaywrightTimeoutError
except ImportError:
    print("Thiếu thư viện playwright. Vui lòng cài đặt: pip install playwright")
    print("Sau đó chạy: playwright install")
    sys.exit(1)


EMAIL_DOMAINS_PATTERN = r"(?:digizmail\.net|copart\.one|outllook\.net|yaaho\.email|skys\.academy)"
EMAIL_REGEX = re.compile(rf"[\w\.-]+@{EMAIL_DOMAINS_PATTERN}", re.IGNORECASE)
URL_REGEX = re.compile(r"https?://[\w\-._~:/?#\[\]@!$&'()*+,;=%]+", re.IGNORECASE)


def extract_first_email_from_html(html: str) -> Optional[str]:
    matches = EMAIL_REGEX.findall(html)
    return matches[0] if matches else None


def remove_overlay_if_present(page: Page) -> None:
    page.evaluate(
        """
        (() => {
          const overlay = document.querySelector('#imap-error');
          if (overlay) overlay.remove();
        })();
        """
    )


def wait_for_inbox_rows(page: Page, timeout_ms: int) -> List[Tuple[str, str]]:
    page.wait_for_selector("div[data-id]", timeout=timeout_ms)
    rows = page.query_selector_all("div[data-id]")
    results: List[Tuple[str, str]] = []
    for row in rows:
        data_id = row.get_attribute("data-id") or ""
        text = row.inner_text() if data_id else ""
        if data_id and text:
            results.append((data_id, text))
    return results


def pick_best_message(candidates: List[Tuple[str, str]]) -> Optional[str]:
    if not candidates:
        return None
    for data_id, text in candidates:
        low = text.lower()
        if "noreply@discord.com" in low:
            return data_id
    verify_keywords = [
        "xác nhận",  
        "verify",
        "verification",
        "email discord",
    ]
    for data_id, text in candidates:
        low = text.lower()
        if "discord" in low and any(k in low for k in verify_keywords):
            return data_id
    for data_id, text in candidates:
        if "discord" in text.lower():
            return data_id
    return candidates[0][0]


def click_message_row(page: Page, data_id: str) -> None:
    remove_overlay_if_present(page)
    locator = page.locator(f"div[data-id='{data_id}']").first
    locator.scroll_into_view_if_needed()
    locator.click(timeout=10_000)


def wait_for_message_content(page: Page, timeout_ms: int = 20_000) -> None:
    try:
        page.wait_for_selector("div[x-show=show] a, iframe", timeout=timeout_ms, state="attached")
    except PlaywrightTimeoutError:
        pass


def collect_links_from_frame(frame: Frame) -> List[str]:
    links: List[str] = []
    for a in frame.query_selector_all("a[href]"):
        href = a.get_attribute("href")
        if href and href.startswith("http"):
            links.append(href)
    text = frame.content() or ""
    links.extend(URL_REGEX.findall(text))
    return links


def collect_links_from_page(page: Page) -> List[str]:
    links: List[str] = []

    for frame in page.frames:
        try:
            links.extend(collect_links_from_frame(frame))
        except Exception:
            continue

    containers = [
        "div[x-show=show]",
        "div.mail, div.email, div.message, div.message-content, .prose",
        "section, article",
    ]
    for sel in containers:
        for a in page.query_selector_all(f"{sel} a[href]"):
            href = a.get_attribute("href")
            if href and href.startswith("http"):
                links.append(href)
        try:
            container = page.query_selector(sel)
            if container:
                inner_html = container.inner_html()
                links.extend(URL_REGEX.findall(inner_html))
        except Exception:
            pass

    if not links:
        for a in page.query_selector_all("a[href]"):
            href = a.get_attribute("href")
            if href and href.startswith("http"):
                links.append(href)
        try:
            links.extend(URL_REGEX.findall(page.content()))
        except Exception:
            pass

    seen = set()
    unique_links: List[str] = []
    for link in links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)
    return unique_links


def filter_external_links(links: List[str]) -> List[str]:
    filtered = []
    for lnk in links:
        low = lnk.lower()
        if "tmailpro.cc" in low:
            continue
        if low.startswith("mailto:"):
            continue
        if any(low.endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".css", ".js")):
            continue
        filtered.append(lnk)
    return filtered


def find_preferred_verify_anchor(page: Page) -> Optional[str]:
    texts = [
        "Verify Email",
        "Xác Nhận",
        "Xác minh",
        "Xac Nhan",
        "Xac minh",
    ]
    for frame in page.frames:
        for t in texts:
            try:
                loc = frame.locator(f"a:has-text('{t}')").first
                if loc.count() > 0:
                    href = loc.get_attribute("href")
                    if href and href.startswith("http"):
                        return href
            except Exception:
                continue
    for t in texts:
        try:
            loc = page.locator(f"a:has-text('{t}')").first
            if loc.count() > 0:
                href = loc.get_attribute("href")
                if href and href.startswith("http"):
                    return href
        except Exception:
            continue
    return None


def pick_discord_verify_link(links: List[str]) -> Optional[str]:
    if not links:
        return None
    priorities = ["discord.com", "click.discord.com", "discordapp.com"]
    lower_links = [(lnk, lnk.lower()) for lnk in links]
    for lnk, low in lower_links:
        if any(p in low for p in priorities) and ("verify" in low or "email" in low):
            return lnk
    for lnk, low in lower_links:
        if any(p in low for p in priorities):
            return lnk
    return None


def main(wait_seconds: int = 100) -> int:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://www.tmailpro.cc/", wait_until="domcontentloaded", timeout=60_000)

        html = page.content()
        email = extract_first_email_from_html(html)
        if not email:
            print(Colorate.Vertical(Colors.red_to_white, "ERROR: Không Thể Trích Xuất Email", file=sys.stderr))
            return 2

        print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Using email = {email}"))
        sys.stdout.flush()
        deadline = time.time() + 100
        chosen_id: Optional[str] = None
        while time.time() < deadline and not chosen_id:
            try:
                candidates = wait_for_inbox_rows(page, timeout_ms=2_000)
                chosen_id = pick_best_message(candidates)
                if chosen_id:
                    break
            except PlaywrightTimeoutError:
                pass

        if not chosen_id:
            print(Colorate.Vertical(Colors.red_to_white,"Không tìm thấy tin nhắn trong thời gian chờ"))
            return 0

        try:
            click_message_row(page, chosen_id)
        except PlaywrightTimeoutError:
            remove_overlay_if_present(page)
            page.evaluate(
                """
                (id) => {
                  const el = document.querySelector(`div[data-id="${id}"]`);
                  if (el) el.click();
                }
                """,
                chosen_id,
            )

        wait_for_message_content(page, timeout_ms=20_000)
        page.wait_for_timeout(2000)
        preferred = find_preferred_verify_anchor(page)
        if preferred:
            print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {preferred}"))
            return 0
        links = collect_links_from_page(page)
        links = filter_external_links(links)
        discord_link = pick_discord_verify_link(links)

        if discord_link:
            print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {discord_link}"))
            return 0
        else:
            for l in links:
                print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link = {l}"))

        return 0


if __name__ == "__main__":
    wait_s = 200
    if len(sys.argv) > 1:
        try:
            wait_s = int(sys.argv[1])
        except ValueError:
            pass
    sys.exit(main(wait_s))
