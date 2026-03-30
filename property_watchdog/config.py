"""Load and validate configuration."""

from dataclasses import dataclass
from pathlib import Path

import yaml

DEFAULT_CONFIG_PATH = Path("config.yaml")


@dataclass
class SMTPConfig:
    host: str
    port: int
    user: str
    password: str
    use_tls: bool = True


@dataclass
class Config:
    listing_url: str
    smtp: SMTPConfig
    recipients: list[str]
    db_path: str | None = None
    proxy: str | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "Config":
        """Build Config from a dict (e.g. from YAML)."""
        listing_url = data.get("listing_url")
        if not listing_url or not isinstance(listing_url, str):
            raise ValueError("config must have a non-empty 'listing_url' string")

        smtp_data = data.get("smtp")
        if not isinstance(smtp_data, dict):
            raise ValueError("config must have an 'smtp' object")
        smtp = SMTPConfig(
            host=_require_str(smtp_data, "host", "smtp.host"),
            port=_require_int(smtp_data, "port", "smtp.port"),
            user=_require_str(smtp_data, "user", "smtp.user"),
            password=_require_str(smtp_data, "password", "smtp.password"),
            use_tls=smtp_data.get("use_tls", True),
        )

        recipients = data.get("recipients")
        if not isinstance(recipients, list) or not all(
            isinstance(r, str) and r for r in recipients
        ):
            raise ValueError("config must have 'recipients' as a non-empty list of strings")

        db_path = data.get("db_path")
        if db_path is not None and not isinstance(db_path, str):
            raise ValueError("config 'db_path' must be a string or omitted")

        proxy = data.get("proxy")
        if proxy is not None:
            if not isinstance(proxy, str):
                raise ValueError("config 'proxy' must be a string in format 'ip:port' or a URL")
            proxy = proxy.strip() or None

        return cls(
            listing_url=listing_url.strip(),
            smtp=smtp,
            recipients=list(recipients),
            db_path=db_path.strip() if isinstance(db_path, str) and db_path.strip() else None,
            proxy=proxy,
        )


def _require_str(data: dict, key: str, label: str) -> str:
    val = data.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"config must have '{label}' as a non-empty string")
    return val.strip()


def _require_int(data: dict, key: str, label: str) -> int:
    val = data.get(key)
    if val is None:
        raise ValueError(f"config must have '{label}'")
    try:
        return int(val)
    except (TypeError, ValueError):
        raise ValueError(f"config '{label}' must be an integer") from None


def load_config(path: Path | str | None = None) -> Config:
    """Load and validate config from a YAML file."""
    p = Path(path) if path is not None else DEFAULT_CONFIG_PATH
    if not p.is_file():
        raise FileNotFoundError(f"Config file not found: {p}")

    raw = yaml.safe_load(p.read_text())
    if not isinstance(raw, dict):
        raise ValueError("Config file must contain a YAML object")

    return Config.from_dict(raw)
