from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import requests

USER_AGENT = (
    "civic-agent/1.0 "
    "(portfolio project; respectful public-information ingestion)"
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        }
    )
    return session


def fetch_html(url: str, timeout: int = 30) -> str:
    session = build_session()
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    return response.text


def write_json(records: Iterable[dict], path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = list(records)
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
