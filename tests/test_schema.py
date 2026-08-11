from datetime import datetime, timezone

from ingestion.schema import CivicRecord


def test_schema_accepts_valid_record():
    record = CivicRecord(
        source="Example",
        source_type="test",
        title="Example title",
        category="other",
        source_url="https://example.com/item",
        scraped_at=datetime.now(timezone.utc),
    )

    assert record.title == "Example title"
