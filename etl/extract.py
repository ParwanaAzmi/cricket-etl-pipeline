import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "https://api.cricapi.com/v1/currentMatches"
RAW_DIR = Path(os.getenv("RAW_DIR", "data/raw"))


def extract() -> str:
    """Call the API, save the untouched response, return the file path."""
    api_key = os.environ.get("CRICKET_API_KEY")
    if not api_key:
        raise RuntimeError("CRICKET_API_KEY environment variable is not set")

    try:
        response = requests.get(
            URL,
            params={"apikey": api_key, "offset": 0},
            timeout=30,
        )
    except requests.RequestException as error:
        # The original message contains the URL, which includes the API key
        raise RuntimeError(f"Request failed: {type(error).__name__}") from None

    if response.status_code != 200:
        raise RuntimeError(f"API returned HTTP {response.status_code}")

    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError(f"Invalid JSON response from API: {exc}") from exc

    if payload.get("status") != "success":
        raise RuntimeError(f"API error: {payload.get('reason', 'unknown')}")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"matches_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    payload.pop("apikey", None)  # never store the key
    path.write_text(json.dumps(payload), encoding="utf-8")
    return str(path)
