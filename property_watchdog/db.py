"""JSON database for seen property IDs/URLs."""

import json
import logging
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path("data/seen_properties.json")


def _default_data() -> dict:
    return {"seen_ids": [], "updated": None}


def load_db(path: Path | str | None = None) -> dict:
    """Load DB from JSON file. Returns default structure if file does not exist."""
    p = Path(path) if path is not None else DEFAULT_DB_PATH
    if not p.exists():
        return _default_data()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or "seen_ids" not in data:
            return _default_data()
        if not isinstance(data["seen_ids"], list):
            data["seen_ids"] = []
        return data
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("Could not load db from %s: %s. Using empty db.", p, e)
        return _default_data()


def save_db(data: dict, path: Path | str | None = None) -> None:
    """Save DB to JSON file. Creates parent dirs if needed."""
    p = Path(path) if path is not None else DEFAULT_DB_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    data = dict(data)
    data["updated"] = datetime.now(timezone.utc).isoformat()
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def get_seen_ids(path: Path | str | None = None) -> set[str]:
    """Return set of seen property IDs (URLs)."""
    data = load_db(path)
    ids = data.get("seen_ids") or []
    return set(ids) if isinstance(ids, list) else set()


def merge_seen(ids: list[str], path: Path | str | None = None) -> None:
    """Add the given IDs to the DB and save."""
    data = load_db(path)
    seen = list(data.get("seen_ids") or [])
    for i in ids:
        if i and i not in seen:
            seen.append(i)
    data["seen_ids"] = seen
    save_db(data, path)
