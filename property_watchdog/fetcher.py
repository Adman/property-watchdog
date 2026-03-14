"""Shared HTTP fetch for parsers."""

import logging
from urllib.parse import urljoin

import requests

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 30
DEFAULT_HEADERS = {
    "User-Agent": "Property-Watchdog/1.0 (property listing monitor)",
    "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en,sk;q=0.9",
}


def fetch(url: str, *, timeout: int = DEFAULT_TIMEOUT) -> str:
    """
    Fetch a URL and return response text (UTF-8).
    Raises requests.RequestException on failure.
    """
    resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    resp.raise_for_status()
    resp.encoding = resp.encoding or "utf-8"
    return resp.text


def absolute_url(base_url: str, path: str) -> str:
    """Turn a relative path or URL into an absolute URL."""
    return urljoin(base_url, path)
