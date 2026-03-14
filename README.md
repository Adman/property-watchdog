# Property-Watchdog

Monitor property listings and get notified by email when new listings appear.

## Setup

- **Python**: 3.12+
- **Package manager**: [UV](https://docs.astral.sh/uv/)

Install dependencies:

```bash
uv sync
```

## Configuration

1. Copy the example config and edit it:

   ```bash
   cp config.example.yaml config.yaml
   ```

2. Set in `config.yaml`:
   - **listing_url**: The search results URL to monitor (e.g. nehnutelnosti.sk)
   - **smtp**: Your SMTP server (host, port, user, password, use_tls)
   - **recipients**: List of email addresses to notify

3. Optional: **db_path** – path to the JSON file that stores already-seen listing IDs (default: `data/seen_properties.json`).

## Run

From the project root:

```bash
uv run python main.py
```

Optional config path:

```bash
uv run python main.py --config /path/to/config.yaml
```

## Scheduling (cron)

Run periodically, e.g. every hour:

```cron
0 * * * * cd /path/to/property-watchdog && uv run python main.py
```

Exit code is 0 on success and non-zero on config/network/email errors, so you can alert on failure.

## Supported portals

- **nehnutelnosti.sk**

## How it works

1. Loads config and fetches the listing URL with the appropriate parser.
2. Parses all pages (pagination) and collects property links and details.
3. Compares with the local JSON DB of already-seen IDs.
4. If there are new listings, builds an email (with `?` for missing fields) and sends it to all recipients.
5. Saves the new IDs to the DB so they are not reported again.
