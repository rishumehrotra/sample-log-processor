from datetime import datetime
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field


ModuleKind = Literal["tutorial", "faq", "howto", "learning_path"]


# ---------------------------------------------------------------------
# Existing structured ingestion (keep for internal usage)
# ---------------------------------------------------------------------

class MeetingNoteIn(BaseModel):
    external_id: Optional[str] = None
    project_id: str
    role: str
    meeting_series: Optional[str] = None
    occurred_at: datetime
    content: str


class IngestNotesRequest(BaseModel):
    notes: List[MeetingNoteIn]
    regenerate_existing: bool = Field(
        default=False,
        description="If true, bump versions for existing topics when regenerating.",
    )


# ---------------------------------------------------------------------
# NEW: Mapping-based ingestion for CSV inputs
# ---------------------------------------------------------------------

class ColumnMapping(BaseModel):
    """
    Maps CSV/dataframe column names to MeetingNote fields.

    If you need static values (CSV does not contain project_id / role),
    pass strings like "__STATIC_LongBeachCouncil".
    """
    external_id: Optional[str] = None
    project_id: str
    role: str
    meeting_series: Optional[str] = None
    occurred_at: str
    content: str


class IngestMappedRowsRequest(BaseModel):
    """
    Generic ingestion for arbitrary CSV/df schemas.
    - rows: list of dicts (CSV rows)
    - mapping: column→MeetingNote mapping
    """
    rows: List[Dict[str, Any]]
    mapping: ColumnMapping
    regenerate_existing: bool = False


# ---------------------------------------------------------------------
# Output models
# ---------------------------------------------------------------------

class TrainingModuleOut(BaseModel):
    id: int
    project_id: str
    role: str
    topic: str
    kind: ModuleKind
    title: str
    slug: str
    version: int
    is_latest: bool
    markdown: str
    source_note_ids: List[int]
    created_at: datetime
    updated_at: datetime


class KBGroupOut(BaseModel):
    project_id: str
    role: str
    topics: Dict[str, List[TrainingModuleOut]]


class MemoryView(BaseModel):
    user_id: str
    memories: List[Dict]