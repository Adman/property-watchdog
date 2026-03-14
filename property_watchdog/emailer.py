"""Build and send notification emails for new properties."""

import html
import logging
from datetime import date
import smtplib
from email.mime.text import MIMEText
from email.utils import formataddr

from property_watchdog.config import Config
from property_watchdog.models import Property

logger = logging.getLogger(__name__)

PLACEHOLDER = "?"


def _field(value: str | None) -> str:
    """Return value or placeholder if empty."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return PLACEHOLDER
    return str(value).strip()


def build_body(properties: list[Property]) -> str:
    """Build HTML email body: title is the link text (one clickable link per line). Use ? for missing fields."""
    lines = ["<p>Hello, newly published properties are:</p>", "<ol>"]
    for prop in properties:
        link_raw = prop.link and prop.link.strip() or None
        title = _field(prop.title)
        address = _field(prop.address)
        rooms = _field(prop.rooms)
        square_meters = _field(prop.square_meters)
        price = _field(prop.price)
        # Title contains the link: show as single clickable link to shorten the email
        if link_raw:
            title_part = f'<a href="{html.escape(link_raw)}">{html.escape(title)}</a>'
        else:
            title_part = html.escape(title)
        line = (
            f"<li>{title_part} – {html.escape(address)}, {html.escape(rooms)}, "
            f"{html.escape(square_meters)}, {html.escape(price)}</li>"
        )
        lines.append(line)
    lines.append("</ol>")
    return "\n".join(lines)


def send_email(config: Config, subject: str, body: str) -> None:
    """Send one email to all recipients from config. Uses SMTP from config."""
    msg = MIMEText(body, "html", "utf-8")
    msg["Subject"] = subject
    msg["From"] = formataddr(("Property Watchdog", config.smtp.user))

    if config.smtp.use_tls:
        with smtplib.SMTP(config.smtp.host, config.smtp.port, timeout=30) as smtp:
            smtp.starttls()
            smtp.login(config.smtp.user, config.smtp.password)
            for recipient in config.recipients:
                msg["To"] = recipient
                smtp.sendmail(config.smtp.user, recipient, msg.as_string())
                logger.info("Sent email to %s", recipient)
    else:
        with smtplib.SMTP(config.smtp.host, config.smtp.port, timeout=30) as smtp:
            smtp.login(config.smtp.user, config.smtp.password)
            for recipient in config.recipients:
                msg["To"] = recipient
                smtp.sendmail(config.smtp.user, recipient, msg.as_string())
                logger.info("Sent email to %s", recipient)


def notify_new_properties(config: Config, properties: list[Property]) -> None:
    """Build body from properties and send to all recipients."""
    if not properties:
        return
    body = build_body(properties)
    today = date.today().isoformat()
    subject = f"Property Watchdog: New properties {today}"
    send_email(config, subject, body)
