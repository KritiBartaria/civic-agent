from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ingestion.schema import CivicRecord
from ingestion.utils import fetch_html, utc_now, write_json

BASE_URL = "https://www.parsippany.net"
NOTICES_URL = f"{BASE_URL}/notice/index"
OUTPUT_PATH = Path("data/raw/parsippany_notices.json")

CATEGORY_MAP = {
    "employment notice": "job",
    "legal notice": "legal_notice",
    "council agendas": "council_agenda",
    "board agendas and meeting minutes": "board_agenda_minutes",
    "notice to bidders": "bid_notice",
}

POSTED_RE = re.compile(
    r"Posted:\s*(\d{2}/\d{2}/\d{4}),\s*(\d{1,2}:\d{2}\s*[AP]M)",
    re.IGNORECASE,
)


def clean_text(value: str | None) -> str:
    return " ".join((value or "").split())


def parse_posted_datetime(text: str) -> datetime | None:
    match = POSTED_RE.search(text)
    if not match:
        return None
    value = f"{match.group(1)} {match.group(2)}"
    return datetime.strptime(value, "%m/%d/%Y %I:%M %p")


def map_category(label: str) -> str:
    normalized = clean_text(label).lower()
    normalized = re.sub(r"^new\s+", "", normalized)
    return CATEGORY_MAP.get(normalized, "other")


def _find_card_from_detail_link(detail_link):
    # The current site uses card-like wrappers, but the fallback chain makes
    # the parser more tolerant of harmless HTML wrapper changes.
    return (
        detail_link.find_parent(class_=re.compile(r"community-event", re.I))
        or detail_link.find_parent("article")
        or detail_link.find_parent("li")
        or detail_link.find_parent("div")
    )


def parse_notices(html: str) -> list[CivicRecord]:
    soup = BeautifulSoup(html, "html.parser")
    scraped_at = utc_now()
    results: list[CivicRecord] = []
    seen_urls: set[str] = set()

    detail_links = soup.find_all(
        "a", href=lambda href: href and "/Notice/Details/" in href
    )

    for detail_link in detail_links:
        detail_url = urljoin(BASE_URL, detail_link.get("href", ""))
        if detail_url in seen_urls:
            continue

        card = _find_card_from_detail_link(detail_link)
        if card is None:
            continue

        card_text = clean_text(card.get_text(" ", strip=True))
        if "Posted:" not in card_text:
            continue

        # Prefer the real title row/class used by the current site.
        title_node = (
            card.select_one(".community-event-title-row")
            or card.select_one(".community-event-title")
            or detail_link
        )
        title = clean_text(title_node.get_text(" ", strip=True))

        # Remove labels accidentally included in the title text.
        title = re.sub(r"\bNew\s+(Employment|Legal)\s+Notice\b.*$", "", title, flags=re.I)
        title = re.sub(r"\bPosted:.*$", "", title, flags=re.I).strip()

        # Determine the notice type from the card text.
        label = "other"
        for known_label in CATEGORY_MAP:
            if known_label in card_text.lower():
                label = known_label
                break

        published_at = parse_posted_datetime(card_text)

        attachment = card.find(
            "a",
            href=lambda href: href
            and (
                "/View/ViewFile" in href
                or href.lower().endswith(".pdf")
            ),
        )
        apply_url = (
            urljoin(BASE_URL, attachment.get("href"))
            if attachment and attachment.get("href")
            else None
        )

        if not title:
            continue

        record = CivicRecord(
            source="Township of Parsippany-Troy Hills",
            source_type="township_notice",
            title=title,
            category=map_category(label),
            published_at=published_at,
            description=card_text,
            source_url=detail_url,
            apply_url=apply_url,
            scraped_at=scraped_at,
        )
        results.append(record)
        seen_urls.add(detail_url)

    return results


def run() -> list[CivicRecord]:
    html = fetch_html(NOTICES_URL)
    records = parse_notices(html)
    write_json([record.model_dump(mode="json") for record in records], OUTPUT_PATH)

    print(f"Township notices saved: {len(records)}")
    print(f"Output: {OUTPUT_PATH.resolve()}")
    for record in records:
        print(f"- [{record.category}] {record.title}")

    return records


if __name__ == "__main__":
    run()
