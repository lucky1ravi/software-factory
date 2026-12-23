"""Reads the pages behind the links of a request, so that agents needn't go online.

Only the addresses that the person gave are opened, once each, and only their text is
kept. Addresses inside a private network are refused.
"""

from __future__ import annotations

import ipaddress
import socket
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlsplit

from factory.errors import NotAllowedError

SECONDS = 8
MOST_BYTES = 2_000_000
MOST_CHARACTERS = 40_000
# Not part of what a page says.
UNREAD = {"script", "style", "noscript", "svg", "template", "iframe", "head"}
BREAKS = {"p", "div", "section", "article", "br", "tr", "ul", "ol", "table", "footer"}
AGENT = "software-factory (reads a page that a person linked)"


def check_address(url: str) -> None:
    """Only public web addresses. A link must not reach into anyone's own network."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise NotAllowedError("only http and https addresses are opened")
    try:
        found = socket.getaddrinfo(parts.hostname, parts.port or 443)
    except OSError as error:
        raise NotAllowedError("the address can't be found") from error
    if not all(ipaddress.ip_address(entry[4][0]).is_global for entry in found):
        raise NotAllowedError("the address is inside a private network")


class _Checked(urllib.request.HTTPRedirectHandler):
    """A page may send the reader elsewhere, and there the same rule counts."""

    def redirect_request(
        self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> urllib.request.Request | None:
        check_address(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _Text(HTMLParser):
    """The words of a page, with its headings and lists."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.unread = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        del attrs  # Only the words count.
        if tag in UNREAD:
            self.unread += 1
        elif tag in ("h1", "h2", "h3", "h4"):
            self.parts.append("\n\n" + "#" * (int(tag[1]) + 1) + " ")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in BREAKS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in UNREAD:
            self.unread = max(0, self.unread - 1)
        elif tag in ("h1", "h2", "h3", "h4", *BREAKS):
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.unread:
            self.parts.append(" ".join(data.split()) + " " if data.strip() else "")


def as_text(page: str) -> str:
    """A web page as plain text."""
    reader = _Text()
    reader.feed(page)
    lines = [line.strip() for line in "".join(reader.parts).splitlines()]
    kept: list[str] = []
    for line in lines:
        if line and line != "-" or kept and kept[-1]:
            kept.append("" if line == "-" else line)
    return "\n".join(kept).strip()[:MOST_CHARACTERS]


def fetch_page(url: str) -> str:
    """The text of one public page. Raises NotAllowedError with the reason."""
    check_address(url)
    opener = urllib.request.build_opener(_Checked)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with opener.open(request, timeout=SECONDS) as answer:
            kind = answer.headers.get_content_type()
            if not kind.startswith("text/"):
                raise NotAllowedError(f"it isn't a web page ({kind})")
            raw = answer.read(MOST_BYTES)
            charset = answer.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as error:
        raise NotAllowedError(f"the site answered {error.code}") from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise NotAllowedError("the site didn't answer") from error
    try:
        page = raw.decode(charset, "replace")
    except LookupError:
        page = raw.decode("utf-8", "replace")
    text = as_text(page) if kind == "text/html" else page[:MOST_CHARACTERS]
    if len(text) < 200:
        raise NotAllowedError("the page has almost no text without its scripts")
    return text
