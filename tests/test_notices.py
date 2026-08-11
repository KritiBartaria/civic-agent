from pathlib import Path

from ingestion.scraper_parsippany_notices import parse_notices


def test_parse_notices():
    html = Path("tests/fixtures/parsippany_notices.html").read_text(encoding="utf-8")
    records = parse_notices(html)

    assert len(records) == 2

    assert records[0].title == "Advertisement for Bids – Vail Road Improvements"
    assert records[0].category == "legal_notice"
    assert records[0].published_at.year == 2026
    assert str(records[0].apply_url).startswith("https://www.parsippany.net/View/ViewFile")

    assert records[1].title == "Plumbers Helper"
    assert records[1].category == "job"
