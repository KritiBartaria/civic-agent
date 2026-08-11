from sqlalchemy.orm import Session

from database.models import CivicRecordDB
from ingestion.schema import CivicRecord


def upsert_record(
    db: Session,
    record: CivicRecord,
) -> CivicRecordDB:
    existing = (
        db.query(CivicRecordDB)
        .filter(
            CivicRecordDB.source_url == str(record.source_url)
        )
        .first()
    )

    if existing:
        existing.source = record.source
        existing.source_type = record.source_type
        existing.title = record.title
        existing.category = record.category
        existing.published_at = record.published_at
        existing.description = record.description
        existing.apply_url = (
            str(record.apply_url)
            if record.apply_url
            else None
        )
        existing.location = record.location
        existing.scraped_at = record.scraped_at

        db.commit()
        db.refresh(existing)

        return existing

    db_record = CivicRecordDB(
        source=record.source,
        source_type=record.source_type,
        title=record.title,
        category=record.category,
        published_at=record.published_at,
        description=record.description,
        source_url=str(record.source_url),
        apply_url=(
            str(record.apply_url)
            if record.apply_url
            else None
        ),
        location=record.location,
        scraped_at=record.scraped_at,
    )

    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    return db_record