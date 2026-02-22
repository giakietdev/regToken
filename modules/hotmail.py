

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import re
import html as _html

try:
    import httpx
except Exception:
    httpx = None


API_ENDPOINT = "https://tools.dongvanfb.net/api/graph_messages"


@dataclass
class MailSender:
    name: str
    address: str


@dataclass
class MailItem:
    uid: int
    date: str
    sender: MailSender
    subject: str
    code: str
    message_html: str


class HotmailGraphClient:
    def __init__(self, email: str, refresh_token: str, client_id: str, timeout: float = 20.0) -> None:
        self.email = email
        self.refresh_token = refresh_token
        self.client_id = client_id
        self.timeout = timeout

        if httpx is None:
            raise RuntimeError("httpx chưa được cài đặt. Vui lòng: pip install httpx")

    def fetch_messages(self) -> Dict[str, Any]:
        payload = {
            "email": self.email,
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(API_ENDPOINT, json=payload)
            resp.raise_for_status()
            return resp.json()

    def list_messages(self) -> List[MailItem]:
        data = self.fetch_messages()
        items: List[MailItem] = []

        messages_raw: Any
        if isinstance(data, list):
            messages_raw = data
        elif isinstance(data, dict):
            messages_raw = (
                data.get("messages")
                or data.get("data")
                or data.get("items")
                or []
            )
        else:
            messages_raw = []

        if isinstance(messages_raw, str):
            try:
                parsed = json.loads(messages_raw)
                messages_raw = parsed if isinstance(parsed, list) else []
            except Exception:
                messages_raw = []

        if not isinstance(messages_raw, list):
            messages_raw = []

        for m in messages_raw:
            if not isinstance(m, dict):
                continue

            raw_from: Any = m.get("from") or m.get("sender") or []
            sender: MailSender
            if isinstance(raw_from, list) and raw_from:
                fr = raw_from[0] if isinstance(raw_from[0], dict) else {}
                sender = MailSender(name=str(fr.get("name", "")), address=str(fr.get("address", "")))
            elif isinstance(raw_from, dict):
                sender = MailSender(name=str(raw_from.get("name", "")), address=str(raw_from.get("address", "")))
            else:
                sender = MailSender(name="", address="")

            uid_val = m.get("uid", m.get("id", 0))
            date_val = m.get("date", m.get("receivedAt", ""))
            subject_val = m.get("subject", m.get("title", ""))
            code_val = m.get("code", "")
            body_val = m.get("message", m.get("html", m.get("body", "")))

            try:
                uid_int = int(uid_val)
            except Exception:
                uid_int = 0

            items.append(
                MailItem(
                    uid=uid_int,
                    date=str(date_val or ""),
                    sender=sender,
                    subject=str(subject_val or ""),
                    code=str(code_val or ""),
                    message_html=str(body_val or ""),
                )
            )
        return items

    def find_code(self, preferred_senders: Optional[List[str]] = None, subject_keywords: Optional[List[str]] = None) -> Optional[str]:
        preferred_senders = preferred_senders or [
            "noreply@discord.com",
            "noreply@discordapp.com",
        ]
        subject_keywords = subject_keywords or [
            "discord",
            "verify",
            "mã",
            "code",
        ]
        for item in self.list_messages():
            sender_addr = item.sender.address.lower()
            subject_lower = item.subject.lower()
            if any(s in sender_addr for s in preferred_senders) or any(k in subject_lower for k in subject_keywords):
                if item.code:
                    return item.code
        for item in self.list_messages():
            if item.code:
                return item.code
        return None

    def find_verification_link(
        self,
        preferred_senders: Optional[List[str]] = None,
        subject_keywords: Optional[List[str]] = None,
    ) -> Optional[str]:
        preferred_senders = preferred_senders or [
            "noreply@discord.com",
            "noreply@discordapp.com",
            "@discord.com",
            "@discordapp.com",
        ]
        subject_keywords = subject_keywords or [
            "discord",
            "verify",
            "verification",
            "xác minh",
            "veri",
        ]

        def _extract_urls_from_html(html_text: str) -> List[str]:
            if not html_text:
                return []
            html_text = _html.unescape(html_text)
            urls: List[str] = []
            for m in re.finditer(r"href=\"([^\"]+)\"|href='([^']+)'", html_text, flags=re.IGNORECASE):
                href = m.group(1) or m.group(2)
                if href:
                    urls.append(href.strip())
            for m in re.finditer(r"https?://[^\s\"'<>\)]+", html_text, flags=re.IGNORECASE):
                urls.append(m.group(0).strip())
            seen: set[str] = set()
            unique_urls: List[str] = []
            for u in urls:
                if u not in seen:
                    seen.add(u)
                    unique_urls.append(u)
            return unique_urls

        def _is_discord_domain(u: str) -> bool:
            return bool(
                re.search(
                    r"https?://([a-z0-9-]+\.)*(discord\.com|discordapp\.com)(/|$)",
                    u,
                    flags=re.IGNORECASE,
                )
            )

        def _looks_like_verification(u: str) -> bool:
            return any(k in u.lower() for k in ["verify", "verification", "xác-minh", "xac-minh", "xác%20minh", "xac%20minh", "veri"])

        for item in self.list_messages():
            sender_addr = item.sender.address.lower()
            subject_lower = item.subject.lower()
            if any(s in sender_addr for s in [s.lower() for s in preferred_senders]) or any(
                k in subject_lower for k in [k.lower() for k in subject_keywords]
            ):
                urls = _extract_urls_from_html(item.message_html)
                discord_urls = [u for u in urls if _is_discord_domain(u)]
                for u in discord_urls:
                    if _looks_like_verification(u):
                        return u
                if discord_urls:
                    return discord_urls[0]

        for item in self.list_messages():
            urls = _extract_urls_from_html(item.message_html)
            for u in urls:
                if _is_discord_domain(u) and _looks_like_verification(u):
                    return u
        for item in self.list_messages():
            urls = _extract_urls_from_html(item.message_html)
            for u in urls:
                if _is_discord_domain(u):
                    return u
        return None


def _main_cli() -> None:
    import sys
    from pathlib import Path

    if getattr(sys, 'frozen', False):
        root = Path(sys.executable).parent
    else:
        root = Path(__file__).resolve().parents[1]
    email_list_path = root / "email.txt"
    cfg_path = root / "config.json"
    credentials: List[Dict[str, str]] = []

    if email_list_path.exists():
        try:
            raw = email_list_path.read_text(encoding="utf-8").splitlines()
            for ln in raw:
                line = ln.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [p.strip() for p in line.split("|")]
                if len(parts) < 4:
                    print(f"Bỏ qua dòng không hợp lệ trong email.txt: {line}")
                    continue
                email, _passmail, refresh_token, client_id = parts[:4]
                if email and refresh_token and client_id:
                    credentials.append({
                        "email": email,
                        "refresh_token": refresh_token,
                        "client_id": client_id,
                    })
        except UnicodeDecodeError:
            print("Lỗi encoding file email.txt. Vui lòng kiểm tra file có đúng định dạng UTF-8!")
            sys.exit(1)
        except Exception as e:
            print(f"Lỗi khi đọc file email.txt: {e}")
            sys.exit(1)
        

    if not credentials:
        if not cfg_path.exists():
            print("Không tìm thấy email.txt hoặc config.json ở thư mục gốc.")
            sys.exit(1)
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception as e:  
            print(f"Lỗi đọc config.json: {e}")
            sys.exit(1)

        email = cfg.get("hotmailEmail") or cfg.get("email")
        refresh_token = cfg.get("hotmailRefreshToken") or cfg.get("refresh_token")
        client_id = cfg.get("hotmailClientId") or cfg.get("client_id")

        if not email or not refresh_token or not client_id:
            print("Thiếu thông tin: hotmailEmail, hotmailRefreshToken, hotmailClientId trong config.json")
            sys.exit(1)
        credentials.append({
            "email": str(email),
            "refresh_token": str(refresh_token),
            "client_id": str(client_id),
        })

    for idx, cred in enumerate(credentials, start=1):
        client = HotmailGraphClient(cred["email"], cred["refresh_token"], cred["client_id"])
        try:
            link = client.find_verification_link()
        except Exception:
            continue
        if link:
            print(link)


if __name__ == "__main__":
    _main_cli()



