from sqlalchemy import Column, DateTime, Integer, String, Text

from database.db import Base


class CivicRecordDB(Base):
    __tablename__ = "civic_records"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    source_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False)
    published_at = Column(DateTime, nullable=True)
    description = Column(Text, nullable=True)
    source_url = Column(String, unique=True, nullable=False)
    apply_url = Column(String, nullable=True)
    location = Column(String, nullable=False)
    scraped_at = Column(DateTime, nullable=False)