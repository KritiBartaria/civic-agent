from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl


class CivicRecord(BaseModel):
    source: str = Field(..., description="Human-readable source name")
    source_type: str = Field(..., description="Source category, e.g. township_notice")
    title: str
    category: str
    published_at: Optional[datetime] = None
    description: Optional[str] = None
    source_url: HttpUrl
    apply_url: Optional[HttpUrl] = None
    location: str = "Parsippany-Troy Hills, NJ"
    scraped_at: datetime
