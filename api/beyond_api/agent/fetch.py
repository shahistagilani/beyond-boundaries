"""Fetch a public page and reduce it to text for extraction."""

from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import urljoin, urlparse

import httpx

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


class PageFetchError(Exception):
    """Raised when a source page cannot be read."""


MAX_CHARS = 12000
MAX_BYTES = 1_500_000
MAX_REDIRECTS = 4
_CGNAT = ipaddress.ip_network("100.64.0.0/10")


def _blocked_ip(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if address.version == 4 and address in _CGNAT:
        return True
    return bool(
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_multicast
        or address.is_unspecified
    )


def _blocked_host(hostname: str) -> bool:
    lowered = hostname.lower().rstrip(".")
    if lowered in {"localhost", "127.0.0.1", "::1", "metadata.google.internal"} or lowered.endswith(".local"):
        return True
    try:
        infos = socket.getaddrinfo(lowered, None)
    except socket.gaierror:
        return True
    if not infos:
        return True
    for info in infos:
        address = ipaddress.ip_address(info[4][0])
        if _blocked_ip(address):
            return True
    return False


def _assert_public_http_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise PageFetchError("Use an http or https link.")
    if parsed.username or parsed.password:
        raise PageFetchError("That link cannot be fetched.")
    if _blocked_host(parsed.hostname):
        raise PageFetchError("That link cannot be fetched.")


def fetch_page_text(url: str) -> str:
    current = url
    try:
        with httpx.Client(timeout=12.0, follow_redirects=False, headers=BROWSER_HEADERS) as client:
            for _ in range(MAX_REDIRECTS + 1):
                _assert_public_http_url(current)
                with client.stream("GET", current) as response:
                    if response.is_redirect:
                        location = response.headers.get("location")
                        if not location:
                            raise PageFetchError("Could not read that page.")
                        current = urljoin(str(response.url), location)
                        continue
                    response.raise_for_status()
                    chunks: list[bytes] = []
                    total = 0
                    for chunk in response.iter_bytes():
                        total += len(chunk)
                        if total > MAX_BYTES:
                            raise PageFetchError("That page is too large to read.")
                        chunks.append(chunk)
                    raw = b"".join(chunks)
                    encoding = response.encoding or "utf-8"
                    text = raw.decode(encoding, errors="replace")
                    break
            else:
                raise PageFetchError("That link redirected too many times.")
    except PageFetchError:
        raise
    except Exception as exc:
        raise PageFetchError("Could not read that page.") from exc
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_CHARS]
