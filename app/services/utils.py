from typing import Any, Dict, List
from datetime import datetime

from app.models.db_models import MeetingNote
from app.models.schemas import TrainingModuleOut, ColumnMapping


def slugify(text: str) -> str:
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in text).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug[:80]


def csv_join_ints(ids: List[int]) -> str:
    return ",".join(str(i) for i in ids)


def csv_parse_ints(csv_str: str | None) -> List[int]:
    if not csv_str:
        return []
    return [int(x) for x in csv_str.split(",") if x.strip().isdigit()]


def training_module_to_out(m) -> TrainingModuleOut:
    return TrainingModuleOut(
        id=m.id,
        project_id=m.project_id,
        role=m.role,
        topic=m.topic,
        kind=m.kind,  # type: ignore
        title=m.title,
        slug=m.slug,
        version=m.version,
        is_latest=m.is_latest,
        markdown=m.markdown,
        source_note_ids=csv_parse_ints(m.source_note_ids),
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


# ---------------------------------------------------------------------
# NEW: Universal CSV → MeetingNote mapping utility
# ---------------------------------------------------------------------

def _extract_value(row: Dict[str, Any], col_name: str | None):
    """
    - If col_name starts with "__STATIC_", return static literal.
    - Otherwise fetch row[col_name].
    """
    if not col_name:
        return None

    if col_name.startswith("__STATIC_"):
        return col_name.replace("__STATIC_", "")

    return row.get(col_name)


def map_row_to_meeting_note(row: Dict[str, Any], mapping: ColumnMapping) -> MeetingNote:
    """
    Convert CSV row into internal MeetingNote.
    """
    external_id = _extract_value(row, mapping.external_id)
    project_id = _extract_value(row, mapping.project_id)
    role = _extract_value(row, mapping.role)
    meeting_series = _extract_value(row, mapping.meeting_series)
    content = _extract_value(row, mapping.content)

    # parse timestamp
    ts_raw = _extract_value(row, mapping.occurred_at)
    if isinstance(ts_raw, datetime):
        occurred_at = ts_raw
    else:
        occurred_at = datetime.fromisoformat(str(ts_raw))

    return MeetingNote(
        external_id=str(external_id) if external_id else None,
        project_id=str(project_id),
        role=str(role),
        meeting_series=str(meeting_series) if meeting_series else None,
        occurred_at=occurred_at,
        content=str(content),
    )