from typing import Optional, Dict
from uuid import UUID, uuid4
from datetime import datetime
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON

class Document(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    source_type: str  # upload, email, git, url
    original_name: str
    content_type: str  # code, pdf, article, report
    language: str = "en"

    # Path to the raw file on disk
    file_path: str

    # Metadata and provenance
    provenance: Dict = Field(default={}, sa_column=Column(JSON))

    uploaded_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
