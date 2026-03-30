"""Parser for nehnutelnosti.sk listing pages."""

import logging
import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from property_watchdog.fetcher import fetch, absolute_url
from property_watchdog.models import Property
from property_watchdog.parsers.base import BaseParser

logger = logging.getLogger(__name__)


class NehnutelnostiSkParser(BaseParser):
    """Parser for https://www.nehnutelnosti.sk listing and pagination (MuiPagination-ul)."""

    def fetch_all_properties(self, listing_url: str, *, proxy: str | None = None) -> list[Property]:
        seen_links: set[str] = set()
        properties: list[Property] = []

        page_urls = self._get_listing_page_urls(listing_url, proxy=proxy)
        for url in page_urls:
            try:
                html = fetch(url, proxy=proxy)
                items = self._parse_listing_page(html, base_url=url)
                for prop in items:
                    link = prop.link
                    if link and link not in seen_links:
                        seen_links.add(link)
                        properties.append(prop)
            except Exception as e:
                logger.warning("Failed to fetch or parse %s: %s", url, e)

        return properties

    def _get_listing_page_urls(self, listing_url: str, *, proxy: str | None = None) -> list[str]:
        """Collect first page URL and all pagination links from MuiPagination-ul."""
        urls = [listing_url]
        try:
            html = fetch(listing_url, proxy=proxy)
            soup = BeautifulSoup(html, "html.parser")
            pagination = soup.find(class_="MuiPagination-ul")
            if pagination:
                for a in pagination.find_all("a", href=True):
                    href = a["href"]
                    full = absolute_url(listing_url, href)
                    parsed = urlparse(full)
                    if "page=" in parsed.query and full not in urls:
                        urls.append(full)
        except Exception as e:
            logger.warning("Could not get pagination from %s: %s", listing_url, e)
        return urls

    def _parse_listing_page(self, html: str, base_url: str) -> list[Property]:
        soup = BeautifulSoup(html, "html.parser")
        results = []

        for link_el in soup.find_all("a", href=True):
            href = link_el.get("href", "")
            if "/detail/" not in href:
                continue
            full_link = absolute_url(base_url, href)

            container = link_el.parent
            for _ in range(10):
                if container is None:
                    break
                h2 = container.find("h2")
                if h2 is None:
                    container = container.parent
                    continue
                title = h2.get_text(strip=True) or None

                paragraphs = container.find_all("p")
                address = None
                rooms = None
                square_meters = None
                price = None
                for p in paragraphs:
                    text = p.get_text(strip=True)
                    if not text:
                        continue
                    if (re.search(r"\d+\s+m²", text) or "m²" in text) and len(text) < 30:
                        square_meters = text
                    elif "€" in text and len(text) < 30 and (price is None or "€/m²" not in text):
                        price = text
                    elif re.search(r"\d+\s*izbový|\d+\s*izbov", text, re.I) or "izba" in text.lower():
                        rooms = text
                    elif "," in text and len(text) > 10 and not address:
                        address = text

                results.append(
                    Property(
                        link=full_link,
                        title=title,
                        address=address,
                        rooms=rooms,
                        square_meters=square_meters,
                        price=price,
                    )
                )
                break
            else:
                container = container.parent

        return results
