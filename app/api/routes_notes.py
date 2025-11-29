# app/api/routes_notes.py

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.module_generator import generate_modules_from_notes

router = APIRouter()


# ---------- Request Models ----------

class IngestMappedRowsRequest(BaseModel):
    rows: List[Dict[str, Any]]
    mapping: Dict[str, str]
    regenerate_existing: bool = False

    class Config:
        extra = "allow"   # ignore any extra keys safely


# ---------- Helper to resolve mapping ----------

def resolve_mapped_value(row: Dict[str, Any], mapping_value: Optional[str]) -> Optional[str]:
    """
    Given a raw CSV row and a mapping value:
      - "__STATIC_Foo" => "Foo"
      - "ColumnName"   => row["ColumnName"]
    """
    if not mapping_value:
        return None

    if mapping_value.startswith("__STATIC_"):
        return mapping_value.replace("__STATIC_", "")

    val = row.get(mapping_value)
    if val is None:
        return None
    return str(val)


# ---------- API Routes ----------

@router.post("/ingest_mapped_rows")
def ingest_mapped_rows(req: IngestMappedRowsRequest):
    """
    Accepts:
    {
      "rows": [ {csv columns...}, ... ],
      "mapping": {
          "external_id": "item_id",
          "project_id": "__STATIC_LongBeachCouncil",
          "role": "__STATIC_CityCouncilMeeting",
          "meeting_series": "Meeting_ID",
          "occurred_at": "Date",
          "content": "Transcript"
      },
      "regenerate_existing": false
    }
    """
    try:
        mapped_texts: List[str] = []

        for row in req.rows:
            project_id = resolve_mapped_value(row, req.mapping.get("project_id"))
            role = resolve_mapped_value(row, req.mapping.get("role"))
            meeting_series = resolve_mapped_value(row, req.mapping.get("meeting_series"))
            occurred_at = resolve_mapped_value(row, req.mapping.get("occurred_at"))
            external_id = resolve_mapped_value(row, req.mapping.get("external_id"))
            content = resolve_mapped_value(row, req.mapping.get("content"))

            if not content:
                # Skip rows with no usable text
                continue

            header_lines = []

            if project_id:
                header_lines.append(f"PROJECT: {project_id}")
            if role:
                header_lines.append(f"ROLE: {role}")
            if meeting_series:
                header_lines.append(f"MEETING_SERIES: {meeting_series}")
            if occurred_at:
                header_lines.append(f"MEETING_DATE: {occurred_at}")
            if external_id:
                header_lines.append(f"EXTERNAL_ID: {external_id}")

            combined_text = "\n".join(header_lines + ["", content]).strip()
            if combined_text:
                mapped_texts.append(combined_text)

        if not mapped_texts:
            raise HTTPException(status_code=400, detail="No usable content from provided rows")

        modules = generate_modules_from_notes(mapped_texts)

        return {
            "status": "ok",
            "rows_ingested": len(mapped_texts),
            "modules": modules,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
def health():
    return {"status": "ok"}