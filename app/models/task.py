from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON

class Task(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str
    description: Optional[str] = None
    status: str = "todo"  # todo, in_progress, blocked, done
    project: Optional[str] = None
    owner: Optional[str] = None
    due_date: Optional[datetime] = None

    # Store lists as JSON
    tags: List[str] = Field(default=[], sa_column=Column(JSON))
    related_documents: List[UUID] = Field(default=[], sa_column=Column(JSON))

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
