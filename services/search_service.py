from database.db import SessionLocal
from database.models import CivicRecordDB


def search_records(query: str):
    db = SessionLocal()

    try:
        records = (
            db.query(CivicRecordDB)
            .filter(
                CivicRecordDB.title.ilike(f"%{query}%")
                | CivicRecordDB.description.ilike(f"%{query}%")
            )
            .all()
        )

        return records

    finally:
        db.close()