import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "https://api.cricapi.com/v1/currentMatches"
RAW_DIR = Path(os.getenv("RAW_DIR", "data/raw"))


def extract() -> str:
    """Call the API, save the untouched response, return the file path."""
    try:
        response = requests.get(
            URL,
            params={"apikey": os.environ["CRICKET_API_KEY"], "offset": 0},
            timeout=30,
        )
    except requests.RequestException as error:
        # The original message contains the URL, which includes the API key
        raise RuntimeError(f"Request failed: {type(error).__name__}") from None

    if response.status_code != 200:
        raise RuntimeError(f"API returned HTTP {response.status_code}")
    payload = response.json()
    if payload.get("status") != "success":
        raise RuntimeError(f"API error: {payload.get('reason', 'unknown')}")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"matches_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    payload.pop("apikey", None)  # never store the key
    path.write_text(json.dumps(payload))
    return str(path)
