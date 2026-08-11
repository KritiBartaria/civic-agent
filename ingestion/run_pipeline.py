from __future__ import annotations

from pathlib import Path
from database.db import SessionLocal
from database.repository import upsert_record
from ingestion.scraper_parsippany import run as run_library
from ingestion.scraper_parsippany_notices import run as run_township
from ingestion.utils import write_json


OUTPUT_PATH = Path("data/raw/civic_records.json")


def main() -> None:
    township = run_township()
    library = run_library()

    combined = township + library
    db = SessionLocal()

    try:
        for record in combined:
            upsert_record(db, record)

        print(f"Saved {len(combined)} records to SQLite.")

    finally:
        db.close()
        
    combined_payload = [record.model_dump(mode="json") for record in combined]

    # Deduplicate using source_url.
    unique = {}
    for record in combined_payload:
        unique[str(record["source_url"])] = record

    write_json(unique.values(), OUTPUT_PATH)

    print()
    print("=" * 60)
    print(f"Combined records: {len(unique)}")
    print(f"Final output: {OUTPUT_PATH.resolve()}")
    print("=" * 60)


if __name__ == "__main__":
    main()
