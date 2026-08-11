from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ingestion.schema import CivicRecord
from ingestion.utils import fetch_html, utc_now, write_json

LIBRARY_URL = "https://parsippanylibrary.org/about/employment-opportunities/"
BASE_URL = "https://parsippanylibrary.org"
OUTPUT_PATH = Path("data/raw/parsippany_library_jobs.json")


def clean_text(value: str | None) -> str:
    return " ".join((value or "").split())


def is_probable_job_link(text: str, href: str) -> bool:
    text_l = text.lower()
    href_l = href.lower()
    negative = {
        "home", "about", "contact", "facebook", "instagram",
        "employment opportunities", "apply", "read more"
    }
    if text_l in negative or len(text) < 4:
        return False
    signals = (
        "job" in href_l
        or "employment" in href_l
        or "position" in href_l
        or ".pdf" in href_l
        or any(
            word in text_l
            for word in (
                "assistant", "librarian", "clerk", "manager",
                "specialist", "associate", "technician",
                "coordinator", "director", "page"
            )
        )
    )
    return signals


def parse_library_jobs(html: str) -> list[CivicRecord]:
    soup = BeautifulSoup(html, "html.parser")
    scraped_at = utc_now()
    records: list[CivicRecord] = []
    seen: set[str] = set()

    main = soup.find("main") or soup.body or soup

    for link in main.find_all("a", href=True):
        text = clean_text(link.get_text(" ", strip=True))
        href = link["href"]
        if not is_probable_job_link(text, href):
            continue

        full_url = urljoin(BASE_URL, href)
        key = f"{text.lower()}|{full_url}"
        if key in seen:
            continue

        parent = link.find_parent(["article", "li", "div", "p"])
        description = (
            clean_text(parent.get_text(" ", strip=True))
            if parent is not None
            else text
        )

        record = CivicRecord(
            source="Parsippany-Troy Hills Public Library",
            source_type="library_job",
            title=text,
            category="job",
            published_at=None,
            description=description,
            source_url=full_url,
            apply_url=full_url,
            scraped_at=scraped_at,
        )
        records.append(record)
        seen.add(key)

    return records


def run() -> list[CivicRecord]:
    html = fetch_html(LIBRARY_URL)
    records = parse_library_jobs(html)
    write_json([record.model_dump(mode="json") for record in records], OUTPUT_PATH)

    print(f"Library jobs saved: {len(records)}")
    print(f"Output: {OUTPUT_PATH.resolve()}")
    if records:
        for record in records:
            print(f"- {record.title}")
    else:
        print("No current library jobs detected. This is valid if the page has no openings.")

    return records


if __name__ == "__main__":
    run()
