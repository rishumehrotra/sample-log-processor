from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Any, Dict, List

router = APIRouter()

# 100% flexible row schema
class MappedRow(BaseModel):
    project_id: str = Field(..., description="Unique project ID")
    role: str = Field(..., description="Role/category")
    meeting_date: str = Field(..., description="Date of meeting")
    text: str = Field(..., description="Raw transcript text")

    class Config:
        extra = "allow"  # <-- Accept ANY extra CSV columns


# Fully flexible ingestion wrapper
class IngestRequest(BaseModel):
    rows: List[MappedRow]

    class Config:
        extra = "allow"   # <-- Allows unexpected wrapper fields


@router.post("/ingest_mapped_rows")
async def ingest_mapped_rows(req: IngestRequest):
    try:
        # Debug print to confirm payload structure
        print("\n=== Ingest Request Received ===")
        print(f"Total rows: {len(req.rows)}")
        print(req)

        # Return immediately (proof it's working)
        return {"status": "ok", "rows_received": len(req.rows)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    