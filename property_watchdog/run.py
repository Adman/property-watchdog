"""Main pipeline: config → fetch → diff → email → update DB."""

import argparse
import logging
import sys
from pathlib import Path

from property_watchdog.config import load_config
from property_watchdog.db import get_seen_ids, merge_seen
from property_watchdog.emailer import notify_new_properties
from property_watchdog.parsers import get_parser_for_url

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run(config_path: Path | None = None) -> int:
    """Run the full pipeline. Return 0 on success, non-zero on error."""
    parser = argparse.ArgumentParser(description="Property Watchdog – notify on new listings")
    parser.add_argument(
        "--config",
        type=Path,
        default=config_path or Path("config.yaml"),
        help="Path to config file",
    )
    args = parser.parse_args()

    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        logger.error("%s", e)
        return 1
    except ValueError as e:
        logger.error("Invalid config: %s", e)
        return 1

    listing_url = config.listing_url
    db_path = config.db_path or "data/seen_properties.json"

    p = get_parser_for_url(listing_url)
    if p is None:
        logger.error("No parser for URL: %s", listing_url)
        return 1

    try:
        properties = p.fetch_all_properties(listing_url, proxy=config.proxy)
    except Exception as e:
        logger.exception("Failed to fetch listings: %s", e)
        return 1

    logger.info("Fetched %d properties from listing", len(properties))

    seen = get_seen_ids(db_path)
    new_list: list = []
    for prop in properties:
        link = prop.link
        if link and link not in seen:
            new_list.append(prop)

    if not new_list:
        logger.info("No new properties")
        return 0

    logger.info("Found %d new propert%s", len(new_list), "y" if len(new_list) == 1 else "ies")

    try:
        notify_new_properties(config, new_list)
    except Exception as e:
        logger.exception("Failed to send email: %s", e)
        return 1

    new_ids = [p.link for p in new_list if p.link]
    if new_ids:
        merge_seen(new_ids, db_path)
        logger.info("Updated DB with %d new IDs", len(new_ids))

    return 0


def main() -> None:
    """Entrypoint for main.py."""
    sys.exit(run())


if __name__ == "__main__":
    main()
