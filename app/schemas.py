from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from uuid import UUID

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    project: Optional[str] = None
    tags: List[str] = []

class TaskRead(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    status: str
    project: Optional[str] = None
    tags: List[str]
    created_at: datetime

class IngestResponse(BaseModel):
    doc_id: UUID
    message: str
