import os
import re
import sys
import time
import json
import random
from typing import Any, Dict, List, Optional, Tuple

import requests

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
		cyan = "cyan"
		blue = "blue"

		@staticmethod
		def DynamicMIX(arr):
			return arr[0] if arr else ""

try:
	from bs4 import BeautifulSoup
except ImportError:
	print("Thư viện 'beautifulsoup4' chưa được cài đặt. Vui lòng chạy: pip install beautifulsoup4", file=sys.stderr)
	BeautifulSoup = None


API_BASE = "https://tempmail.id.vn/api"

URL_REGEX = re.compile(r"https?://[\w\-._~:/?#\[\]@!$&'()*+,;=%]+", re.IGNORECASE)
VERIFY_URL_REGEX = re.compile(r"^https://(?:www\.)?discord\.com/verify[?#][^\s]+$", re.IGNORECASE)

AUTH_TOKEN: Optional[str] = None
AUTH_EMAIL = "quangthangnehihihi@gmail.com"
AUTH_PASSWORD = "Quangthang2007@"


def _headers_json() -> Dict[str, str]:
	h = {
		"Content-Type": "application/json",
		"Accept": "application/json",
	}
	if AUTH_TOKEN:
		h["Authorization"] = f"Bearer {AUTH_TOKEN}"
	return h


def _post(path: str, payload: Dict[str, Any], timeout: int = 20) -> requests.Response:
	url = f"{API_BASE}{path}"
	return requests.post(url, json=payload, headers=_headers_json(), timeout=timeout)


def _get(path: str, timeout: int = 20) -> requests.Response:
	url = f"{API_BASE}{path}"
	h = {"Accept": "application/json"}
	if AUTH_TOKEN:
		h["Authorization"] = f"Bearer {AUTH_TOKEN}"
	return requests.get(url, headers=h, timeout=timeout)


def auth_login(email: str, password: str) -> Optional[str]:
	try:
		r = requests.post(
			f"{API_BASE}/auth/login",
			json={"email": email, "password": password},
			headers={
				"Content-Type": "application/json",
				"Accept": "application/json",
			},
			timeout=20,
		)
		data = r.json()
		if not isinstance(data, dict) or not data.get("success"):
			return None
		d = data.get("data") or {}
		token = d.get("token") or d.get("access_token") or data.get("token") or data.get("access_token")
		if not token:
			return None
		return str(token)
	except Exception:
		return None


def _generate_random_user() -> str:
	import string

	PREFERRED_PREFIXES: List[str] = [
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
		"truongquangthangg",
		"thangtruongg",
		"thangdevv",
		"thangcoderr",
		"thangokk",
		"giakiet077",
		"quangthang077"
	]

	def generate_random_name() -> str:
		patterns = [
			lambda: "".join(random.choice(string.ascii_lowercase) for _ in range(random.randint(4, 8))) +
				str(random.randint(10, 9999)) +
				"".join(random.choice(string.ascii_lowercase) for _ in range(random.randint(2, 4))),
			lambda: str(random.randint(100, 9999)) +
				"".join(random.choice(string.ascii_lowercase) for _ in range(random.randint(5, 10))) +
				str(random.randint(10, 999)),
			lambda: "".join(random.choice(string.ascii_lowercase) for _ in range(random.randint(6, 12))),
			lambda: "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(random.randint(8, 15))),
		]
		return random.choice(patterns)()

	if PREFERRED_PREFIXES and random.random() < 0.85:
		base = random.choice(PREFERRED_PREFIXES)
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
	username = "".join(safe).strip()
	if not username:
		username = "".join(random.choice(letters) for _ in range(random.randint(8, 12)))

	username = username[:20]
	if len(username) < 8:
		username += "".join(random.choice(letters) for _ in range(8 - len(username)))
	return username


def create_email(domain: str = "hoanggiakiet.com", user: Optional[str] = None) -> Tuple[str, int]:
	payload = {
		"user": user or _generate_random_user(),
		"domain": domain,
		"generate_guest_link": True,
		"guest_link_expiration_days": 1,
	}
	r = _post("/email/create", payload)
	data = r.json()
	if not data.get("success"):
		raise RuntimeError(f"Create email failed: {data}")
	d = data.get("data") or {}
	email = d.get("email")
	ident = d.get("id")
	if not email or not ident:
		raise RuntimeError(f"Invalid create response: {data}")
	return email, int(ident)


def list_messages_by_email_id(email_id: int, page: int = 1) -> Dict[str, Any]:
	r = _get(f"/email/{email_id}?page={page}")
	data = r.json()
	if not data.get("success"):
		raise RuntimeError(f"List messages failed: {data}")
	return data.get("data") or {}

def get_message(message_id: int) -> Dict[str, Any]:
	r = _get(f"/message/{message_id}")
	data = r.json()
	if not data.get("success"):
		raise RuntimeError(f"Get message failed: {data}")
	return data.get("data") or {}


def delete_emails(emails: List[str]) -> Dict[str, Any]:
	r = _post("/email/delete", {"emails": emails})
	return r.json()


def collect_links_from_html_and_text(html: str, text: str) -> List[str]:
	links: List[str] = []
	try:
		if BeautifulSoup and html:
			try:
				soup = BeautifulSoup(html, "html.parser")
				for a in soup.find_all("a", href=True):
					href = a.get("href")
					if href and href.startswith("http"):
						links.append(href)
			except Exception:
				pass
		links.extend(URL_REGEX.findall(html or ""))
		links.extend(URL_REGEX.findall(text or ""))
	except Exception:
		pass
	seen = set()
	out: List[str] = []
	for lnk in links:
		if lnk not in seen:
			seen.add(lnk)
			out.append(lnk)
	return out


def pick_discord_verify_link(links: List[str]) -> Optional[str]:
	if not links:
		return None
	priorities = [
		"click.discord.com/ls/click",
		"click.discord.com",
		"discord.com/verify",
		"discord.com",
	]
	lower_links = [(lnk, lnk.lower()) for lnk in links]
	for lnk, low in lower_links:
		if ("click.discord.com" in low) and ("verify" in low or "email" in low or "/ls/click" in low):
			return lnk
	for lnk, low in lower_links:
		if "discord.com/verify" in low:
			return lnk
	for lnk, low in lower_links:
		if any(p in low for p in priorities):
			return lnk
	return None


def extract_exact_verify_url(candidates: List[str]) -> Optional[str]:
	for c in candidates:
		if VERIFY_URL_REGEX.match(c.strip()):
			return c.strip()
	return None


def resolve_click_redirect(url: str, max_hops: int = 10, timeout: int = 15) -> str:
	try:
		session = requests.Session()
		session.headers.update({
			"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
			"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
			"Accept-Language": "en-US,en;q=0.9",
			"Accept-Encoding": "gzip, deflate, br",
			"Connection": "keep-alive",
			"Upgrade-Insecure-Requests": "1",
		})
		current = url
		visited = set()
		
		for hop in range(max_hops):
			if current in visited:
				break
			visited.add(current)
			
			if VERIFY_URL_REGEX.match(current):
				return current
			
			if current.lower().rstrip("/") == "https://discord.com" or current.lower().rstrip("/") == "http://discord.com":
				break
			
			try:
				r = session.get(current, allow_redirects=False, timeout=timeout)
				
				location = r.headers.get("Location") or r.headers.get("location")
				if location:
					from urllib.parse import urljoin
					if location.startswith("/"):
						next_url = urljoin(current, location)
					else:
						next_url = location
					current = next_url
					if VERIFY_URL_REGEX.match(current):
						return current
					if current.lower().rstrip("/") in ("https://discord.com", "http://discord.com"):
						break
					continue
				
				if r.status_code == 200:
					try:
						html = r.text or ""
					except Exception:
						html = ""
					
					if html:
						meta_refresh = re.search(
							r'<meta[^>]*http-equiv=["\']refresh["\'][^>]*content=["\'][^;]*;\s*url=([^"\']+)["\']',
							html,
							re.IGNORECASE
						)
						if meta_refresh:
							from urllib.parse import urljoin
							next_url = meta_refresh.group(1).strip()
							if not next_url.startswith("http"):
								next_url = urljoin(current, next_url)
							current = next_url
							if VERIFY_URL_REGEX.match(current):
								return current
							continue
						
						js_redirects = re.findall(
							r'(?:window\.location|location\.href|location\.replace)\s*[=:]\s*["\']([^"\']+)["\']',
							html,
							re.IGNORECASE
						)
						if js_redirects:
							from urllib.parse import urljoin
							next_url = js_redirects[0].strip()
							if not next_url.startswith("http"):
								next_url = urljoin(current, next_url)
							current = next_url
							if VERIFY_URL_REGEX.match(current):
								return current
							continue
						
						if BeautifulSoup:
							try:
								soup = BeautifulSoup(html, "html.parser")
								all_links = []
								for a in soup.find_all("a", href=True):
									href = a.get("href", "").strip()
									if href.startswith("http"):
										all_links.append(href)
									elif href.startswith("/"):
										from urllib.parse import urljoin
										all_links.append(urljoin(current, href))
								
								for link in all_links:
									if VERIFY_URL_REGEX.match(link):
										return link
									if "discord.com/verify" in link.lower() and link.lower().rstrip("/") != "https://discord.com/verify":
										current = link
										break
							except Exception:
								pass
						
						urls_in_html = URL_REGEX.findall(html)
						for found_url in urls_in_html:
							if VERIFY_URL_REGEX.match(found_url):
								return found_url
							low_url = found_url.lower()
							if "discord.com/verify" in low_url and low_url.rstrip("/") not in ("https://discord.com/verify", "http://discord.com/verify"):
								current = found_url
								break
				
				break
				
			except requests.exceptions.TooManyRedirects:
				try:
					r = session.get(current, allow_redirects=True, timeout=timeout)
					final_url = getattr(r, "url", None) or current
					if VERIFY_URL_REGEX.match(final_url):
						return final_url
					current = final_url
				except Exception:
					break
			except Exception:
				break
		
		if current.lower().rstrip("/") in ("https://discord.com", "http://discord.com"):
			return url
		
		if "click.discord.com" in current.lower() and not VERIFY_URL_REGEX.match(current):
			try:
				r = session.get(current, allow_redirects=True, timeout=timeout)
				final_url = getattr(r, "url", None) or current
				if final_url.lower().rstrip("/") in ("https://discord.com", "http://discord.com"):
					return url
				if VERIFY_URL_REGEX.match(final_url):
					return final_url
				return final_url
			except Exception:
				pass
		
		if current.lower().rstrip("/") not in ("https://discord.com", "http://discord.com"):
			return current
		return url
	except Exception as e:
		return url


def wait_for_first_message_id(email_id: int, timeout_seconds: int = 120, poll_interval: float = 2.0) -> Optional[int]:
	deadline = time.time() + max(5, timeout_seconds)
	while time.time() < deadline:
		data = list_messages_by_email_id(email_id)
		items = data.get("items") or []
		if items:
			def score(item: Dict[str, Any]) -> int:
				score_val = 0
				frm = (item.get("from") or "").lower()
				sub = (item.get("subject") or "").lower()
				if "discord" in frm:
					score_val += 50
				if "noreply@discord.com" in frm:
					score_val += 80
				if "discord" in sub:
					score_val += 40
				return score_val

			best = sorted(items, key=score, reverse=True)[0]
			return int(best.get("id"))
		try:
			print(Colorate.Vertical(Colors.cyan_to_green, "Chưa có thư, đang đợi..."))
		except Exception:
			pass
		time.sleep(poll_interval)
	return None


def open_verify_link(verify_url: str) -> None:
	try:
		requests.get(verify_url, timeout=20)
	except Exception:
		pass


def main(wait_seconds: int = 120) -> int:
	try:
		global AUTH_TOKEN
		if AUTH_EMAIL and AUTH_PASSWORD:
			tok = auth_login(AUTH_EMAIL, AUTH_PASSWORD)
			if tok:
				AUTH_TOKEN = tok
				print(Colorate.Vertical(Colors.cyan_to_green, "Đăng nhập thành công"))
			else:
				print(Colorate.Vertical(Colors.red_to_white, "Đăng nhập thất bại, tiếp tục với chế độ khách"))

		email, email_id = create_email(domain="hoanggiakiet.com")
		print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Đã tạo email: {email}, id: {email_id}"))
		sys.stdout.flush()

		msg_id = wait_for_first_message_id(email_id=email_id, timeout_seconds=wait_seconds)
		if not msg_id:
			print(Colorate.Vertical(Colors.red_to_white, "Không tìm thấy tin nhắn trong thời gian chờ"))
			try:
				delete_emails([email])
			except Exception:
				pass
			return 0

		print(Colorate.Vertical(Colors.cyan_to_green, f"Nhận được message id: {msg_id}"))

		msg = get_message(msg_id)
		body_html = msg.get("body") or ""
		body_text = ""
		links = collect_links_from_html_and_text(body_html, body_text)

		verify = extract_exact_verify_url(links)
		if verify:
			print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {verify}"))
			try:
				delete_emails([email])
			except Exception:
				pass
			return 0
		
		for lnk in links:
			low = lnk.lower()
			if "click.discord.com" in low:
				final = resolve_click_redirect(lnk)
				if final and VERIFY_URL_REGEX.match(final):
					verify = final
					break
				if final and final.lower().rstrip("/") in ("https://discord.com", "http://discord.com"):
					continue

		if not verify:
			print(Colorate.Vertical(Colors.red_to_white, "Không tìm thấy link xác minh Discord trong email"))
			try:
				delete_emails([email])
			except Exception:
				pass
			return 0

		print(Colorate.Vertical(Colors.DynamicMIX([Colors.cyan, Colors.blue]), f"Link Very = {verify}"))

		open_verify_link(verify)
		time.sleep(15)

		del_resp = delete_emails([email])
		try:
			msg_txt = json.dumps(del_resp, ensure_ascii=False)
		except Exception:
			msg_txt = str(del_resp)
		print(Colorate.Vertical(Colors.cyan_to_green, f"Đã xóa email: {email} -> {msg_txt}"))
		return 0
	except KeyboardInterrupt:
		return 0
	except Exception as e:
		print(Colorate.Vertical(Colors.red_to_white, f"ERROR: {e}"), file=sys.stderr)
		return 1


if __name__ == "__main__":
	wait_s = 120
	if len(sys.argv) > 1:
		try:
			wait_s = int(sys.argv[1])
		except ValueError:
			pass
	sys.exit(main(wait_s))


