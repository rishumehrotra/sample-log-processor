from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class MeetingNote(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    external_id: Optional[str] = Field(default=None, index=True)
    project_id: str = Field(index=True)
    role: str = Field(index=True)  # e.g. "onboarding_pm", "support_engineer"
    meeting_series: Optional[str] = Field(default=None, index=True)
    occurred_at: datetime = Field(index=True)
    content: str

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TrainingModule(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    project_id: str = Field(index=True)
    role: str = Field(index=True)
    topic: str = Field(index=True)  # canonical topic name
    kind: str = Field(index=True)   # tutorial | faq | howto | learning_path

    title: str
    slug: str = Field(index=True)
    version: int = Field(index=True)
    is_latest: bool = Field(default=True, index=True)

    markdown: str
    metadata_json: Optional[str] = Field(default=None)
    source_note_ids: Optional[str] = Field(default=None)  # CSV of meeting_note ids

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)