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


def _normalize_proxy(proxy: str) -> str:
    """
    Normalize proxy string to a full URL usable by `requests`.
    Supports either `ip:port` or an already-formed URL.
    """
    proxy = proxy.strip()
    if not proxy:
        return proxy
    if "://" in proxy:
        return proxy
    return f"http://{proxy}"


def fetch(url: str, *, timeout: int = DEFAULT_TIMEOUT, proxy: str | None = None) -> str:
    """
    Fetch a URL and return response text (UTF-8).
    When `proxy` is set, route the request via the given HTTP proxy.
    When `proxy` is not set, do not use any proxy settings from environment variables.
    """
    proxies = None
    if proxy:
        proxy_url = _normalize_proxy(proxy)
        proxies = {"http": proxy_url, "https": proxy_url}

    # Disable any proxy configuration from environment variables (HTTP(S)_PROXY).
    # If `proxies` is None, this will make the request go direct.
    session = requests.Session()
    session.trust_env = False
    resp = session.get(url, headers=DEFAULT_HEADERS, timeout=timeout, proxies=proxies)
    resp.raise_for_status()
    resp.encoding = resp.encoding or "utf-8"
    return resp.text


def absolute_url(base_url: str, path: str) -> str:
    """Turn a relative path or URL into an absolute URL."""
    return urljoin(base_url, path)
