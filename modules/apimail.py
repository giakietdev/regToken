import os
import re
import sys
import time
import json
import random
import hashlib
from typing import Any, Dict, List, Optional, Tuple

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
        @staticmethod
        def DynamicMIX(arr):
            return arr[0] if arr else ""

import requests
try:
    from bs4 import BeautifulSoup 
except Exception:
    BeautifulSoup = None


RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "74bce31f7cmshbef89306218598dp16b453jsn237d541e78aa")
RAPIDAPI_HOST = "privatix-temp-mail-v1.p.rapidapi.com"
BASE_URL = f"https://{RAPIDAPI_HOST}"

def load_config() -> Dict[str, Any]:
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

CONFIG = load_config()

URL_REGEX = re.compile(r"https?://[\w\-._~:/?#\[\]@!$&'()*+,;=%]+", re.IGNORECASE)
VERIFY_URL_REGEX = re.compile(r"^https://(?:www\.)?discord\.com/verify(?:[?#].*token=)[^\s]+$", re.IGNORECASE)


def _headers() -> Dict[str, str]:
    return {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": RAPIDAPI_HOST,
    }


def _get(url_path: str, params: Optional[Dict[str, Any]] = None, timeout: int = 15) -> requests.Response:
    url = f"{BASE_URL}{url_path}"
    return requests.get(url, headers=_headers(), params=params, timeout=timeout)


def _md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def list_domains() -> List[str]:
    try:
        r = _get("/request/domains/")
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list):
                return [d for d in data if isinstance(d, str)]
    except Exception:
        pass
    return []

def get_available_domains_from_config() -> List[str]:
    domain_config = CONFIG.get("domain", "tgvis.com")
    if isinstance(domain_config, list):
        domains = []
        for domain in domain_config:
            if isinstance(domain, str) and domain.strip():
                domain = domain.strip()
                if not domain.startswith("@"):
                    domain = "@" + domain
                domains.append(domain)
        return domains if domains else ["@tgvis.com"]
    else:
        domain = str(domain_config)
        if not domain.startswith("@"):
            domain = "@" + domain
        return [domain]

AVAILABLE_DOMAINS = get_available_domains_from_config()


quangthangcoderne: List[str] = [
    "hoanggiakiet",
    "giakiet",
    "giakiethoang",
    "kiethoanggia",
    "gjakiet",
    "gjakjet",
    "gjakiethoang",
    "kietok",
    "giakietdev",
    "giakietcoder",
    "hoangkiet",
    "kietsiumanh",
    "gjakje1siuba",
    "gjakje1siumanh",
    "gjakje1hoanq",
    "kiethihi",
    "gjakje1ok",
    "hoanqgiakiet",
    "hoanqkiet",
    "hoanqkietdev",
    "hoanqrakietcoder",
    "hoanqkietok",
    "hoanqkietcoder",
    "kietbadao",
    "quangthangdev",
    "gjakie1siuba",
    "truongquangthang",
    "thangtruong",
    "thangdev",
    "thangcoder",
    "thangok",
    "giakiet07",
    "quangthang07",
    "hoanggiakiett",
    "giakiett",
    "giakiethoangg",
    "kiethoanggiaa",
    "gjakiett",
    "gjakjett",
    "gjakiethoangg",
    "kietokk",
    "giakietdevv",
    "giakietcoderr",
    "hoangkiett",
    "kietsiumanhh",
    "gjakje1siubaa",
    "gjakje1siumanhah",
    "gjakje1hoanqq",
    "kiethihih",
    "gjakje1okk",
    "hoanqgiakiett",
    "hoanqkiett",
    "hoanqkietdevv",
    "hoanqrakietcoderr",
    "hoanqkietokk",
    "hoanqkietcoderr",
    "kietbadaoo",
    "quangthangdevv",
    "gjakie1siubaa",
    "giakietlabo",
    "hoanggiakietlabo",
    "giakietdeptrai",
    "hoanggiakietdeptrai",
    "giakietdangcap",
    "hoanggiakietdangcap",
    "giakiettttttttt"
    "truongquangthangg",
    "thangtruongg",
    "thangdevv",
    "thangcoderr",
    "thangokk",
    "giakiet077",
    "quangthang077"
]


def get_random_domain() -> str:
    domains = get_available_domains_from_config()
    if not domains:
        return "@tgvis.com"
    first_random = random.choice(domains)
    second_random = random.choice(domains)
    return random.choice([first_random, second_random])


def get_available_domains() -> List[str]:
    return get_available_domains_from_config()


def print_available_domains():
    print("Available domains:")
    domains = get_available_domains_from_config()
    for i, domain in enumerate(domains, 1):
        print(f"  {i}. {domain}")


def generate_email(local_part: Optional[str] = None, force_domain: Optional[str] = None, exact_email: Optional[str] = None) -> str:
    domain = get_random_domain()
    if force_domain and isinstance(force_domain, str) and force_domain.strip():
        forced = force_domain.strip()
        if not forced.startswith("@"):
            forced = "@" + forced.lstrip("@")
        domain = forced

    if exact_email and "@" in exact_email:
        local_part_exact = exact_email.split("@", 1)[0]
        return f"{local_part_exact}{domain}"

    def _random_local_part() -> str:
        import string
        
        def generate_random_name():
            patterns = [
                lambda: ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(4, 8))) + 
                        str(random.randint(10, 9999)) + 
                        ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(2, 4))),
                lambda: str(random.randint(100, 9999)) + 
                        ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(5, 10))) + 
                        str(random.randint(10, 999)),
                lambda: ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(6, 12))),
                lambda: ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(random.randint(8, 15))),
                lambda: ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(3, 6))) + 
                        ''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(3, 6))) + 
                        str(random.randint(100, 9999)),
                
            ]
            
            return random.choice(patterns)()
        if quangthangcoderne and random.random() < 0.85:
            base = random.choice(quangthangcoderne)
        else:
            base = generate_random_name()
        rand_len_1 = random.randint(2, 6)
        rand_len_2 = random.randint(1, 4)
        letters = string.ascii_lowercase + string.digits
        suffix1 = "".join(random.choice(letters) for _ in range(rand_len_1))
        suffix2 = "".join(random.choice(letters) for _ in range(rand_len_2))
        
        variants = [
            f"{base}{suffix1}{suffix2}",
            f"{base}{suffix1}",
            f"{suffix1}{base}{suffix2}",
            f"{base}{random.randint(100,9999)}{suffix2}",
            f"{base}{random.randint(10,99)}",
            f"{suffix1}{base}",
        ]
        
        pick = random.choice(variants)
        safe = []
        for ch in pick.lower():
            if ch.isalnum():
                safe.append(ch)
        result = "".join(safe).strip()
        if not result:
            result = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(random.randint(8, 12)))
        extra_len = random.randint(4, 10)
        extra = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(extra_len))
        max_base_len = max(1, 64 - len(extra))
        result = result[:max_base_len] + extra
        return result
    if local_part and local_part.strip():
        name = local_part.strip()
    else:
        name = _random_local_part()
    return f"{name}{domain}"


def get_inbox(email: str) -> List[Dict[str, Any]]:
    try:
        box_id = _md5(email.lower())
        r = _get(f"/request/mail/id/{box_id}/")
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list):
                return data
    except Exception:
        pass
    return []


def collect_links_from_message(msg: Dict[str, Any]) -> List[str]:
    links: List[str] = []
    try:
        body_html = (msg.get("mail_html") or "")
        body_text = (msg.get("mail_text") or "")
        if BeautifulSoup and body_html:
            try:
                soup = BeautifulSoup(body_html, "html.parser")
                for a in soup.find_all("a", href=True):
                    href = a.get("href")
                    if href and href.startswith("http"):
                        links.append(href)
            except Exception:
                pass
        links.extend(URL_REGEX.findall(body_html))
        links.extend(URL_REGEX.findall(body_text))
    except Exception:
        pass
    seen = set()
    unique: List[str] = []
    for l in links:
        if l not in seen:
            seen.add(l)
            unique.append(l)
    return unique


def fetch_one_mail(mail_id: str) -> Optional[Dict[str, Any]]:
    try:
        r = _get(f"/request/one_mail/id/{mail_id}/")
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, dict):
                return data
    except Exception:
        return None
    return None


def pick_discord_verify_link(links: List[str]) -> Optional[str]:
    if not links:
        return None
    priorities = ["click.discord.com", "discord.com"]
    lower_links = [(lnk, lnk.lower()) for lnk in links]
    for lnk, low in lower_links:
        if any(p in low for p in priorities) and ("verify" in low or "email" in low):
            return lnk
    for lnk, low in lower_links:
        if any(p in low for p in priorities):
            return lnk
    return None


def score_discord_message(msg: Dict[str, Any]) -> int:
    try:
        frm = (msg.get("mail_from") or "").lower()
        sub = (msg.get("mail_subject") or "").lower()
        body_html = (msg.get("mail_html") or "").lower()
        body_text = (msg.get("mail_text") or "").lower()
        score = 0
        if "noreply@discord.com" in frm:
            score += 120
        if "discord" in frm:
            score += 40
        if "discord" in sub:
            score += 60
        verify_keywords = [
            "verify",
            "verification",
            "xác nhận",
            "xác minh",
            "email discord",
        ]
        if any(k in sub for k in verify_keywords):
            score += 50
        if "discord" in body_html or "discord" in body_text:
            score += 20
        if any(k in body_html for k in ("verify", "verification", "xác nhận", "xác minh")):
            score += 15
        return score
    except Exception:
        return 0


def resolve_click_redirect(url: str, max_hops: int = 5, timeout: int = 12) -> str:
    try:
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Mozilla/5.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        })
        current = url
        for _ in range(max_hops):
            try:
                r = session.head(current, allow_redirects=False, timeout=timeout)
            except Exception:
                r = session.get(current, allow_redirects=False, timeout=timeout)
            loc = r.headers.get("location") or r.headers.get("Location")
            if not loc or r.status_code in (200, 204):
                return r.url if getattr(r, "url", None) else current
            if loc.startswith("/"):
                from urllib.parse import urljoin
                current = urljoin(current, loc)
            else:
                current = loc
        return current
    except Exception:
        return url


def extract_exact_verify_url(candidates: List[str]) -> Optional[str]:
    for c in candidates:
        if VERIFY_URL_REGEX.match(c.strip()):
            return c.strip()
    return None


def main(wait_seconds: int = 100) -> int:
    try:
        env_email = os.getenv("TEMPMail_EMAIL")
        env_domain = os.getenv("TEMPMail_DOMAIN")

        cli_email: Optional[str] = None
        cli_domain: Optional[str] = None

        if len(sys.argv) > 1:
            a1 = sys.argv[1].strip()
            if "@" in a1:
                cli_email = a1
            else:
                try:
                    wait_seconds = int(a1)
                except ValueError:
                    cli_domain = a1
        if len(sys.argv) > 2:
            a2 = sys.argv[2].strip()
            if "@" in a2:
                cli_email = a2
            else:
                cli_domain = a2

        email = generate_email(
            force_domain=(cli_domain or env_domain),
            exact_email=(cli_email or env_email),
        )
        print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Using email = {email}"))
        box_id = _md5(email.lower())
        print(Colorate.Vertical(Colors.cyan_to_green, f"Inbox ID = {box_id}"))
        sys.stdout.flush()

        deadline = time.time() + max(10, wait_seconds)
        seen_ids: set[str] = set()

        while time.time() < deadline:
            inbox = get_inbox(email)
            try:
                print(Colorate.Vertical(Colors.cyan_to_green, f"Đếm thư: {len(inbox)}"))
            except Exception:
                pass

            sorted_msgs = sorted(inbox, key=score_discord_message, reverse=True)

            for msg in sorted_msgs:
                mail_id = str(msg.get("_id") or msg.get("mail_id") or "")
                if not mail_id or mail_id in seen_ids:
                    continue
                seen_ids.add(mail_id)

                links = collect_links_from_message(msg)
                if not links:
                    detail = fetch_one_mail(mail_id)
                    if isinstance(detail, dict):
                        links = collect_links_from_message(detail)

                direct_verify = extract_exact_verify_url(links)
                if direct_verify:
                    print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {direct_verify}"))
                    return 0

                for lnk in links:
                    low = lnk.lower()
                    if "click.discord.com" in low:
                        final = resolve_click_redirect(lnk)
                        if VERIFY_URL_REGEX.match(final or ""):
                            print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {final}"))
                            return 0

            time.sleep(2)

        print(Colorate.Vertical(Colors.red_to_white, "Không tìm thấy tin nhắn trong thời gian chờ"))
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as e:
        print(Colorate.Vertical(Colors.red_to_white, f"ERROR: {e}"), file=sys.stderr)
        return 1


if __name__ == "__main__":
    wait_s = 200
    if len(sys.argv) > 1:
        try:
            wait_s = int(sys.argv[1])
        except ValueError:
            pass
    sys.exit(main(wait_s))