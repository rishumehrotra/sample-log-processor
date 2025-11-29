from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.db import get_session
from app.models.db_models import TrainingModule
from app.models.schemas import TrainingModuleOut, ModuleKind
from app.services.utils import training_module_to_out

router = APIRouter(tags=["modules"])


@router.get("/modules", response_model=List[TrainingModuleOut])
def list_modules(
    session: Session = Depends(get_session),
    project_id: Optional[str] = Query(default=None),
    role: Optional[str] = Query(default=None),
    topic: Optional[str] = Query(default=None),
    kind: Optional[ModuleKind] = Query(default=None),
    latest_only: bool = Query(default=True),
):
    stmt = select(TrainingModule)
    if project_id:
        stmt = stmt.where(TrainingModule.project_id == project_id)
    if role:
        stmt = stmt.where(TrainingModule.role == role)
    if topic:
        stmt = stmt.where(TrainingModule.topic == topic)
    if kind:
        stmt = stmt.where(TrainingModule.kind == kind)
    if latest_only:
        stmt = stmt.where(TrainingModule.is_latest == True)  # noqa: E712

    modules = session.exec(stmt).all()
    return [training_module_to_out(m) for m in modules]


@router.get("/modules/{module_id}", response_model=List[TrainingModuleOut])
def module_with_history(module_id: int, session: Session = Depends(get_session)):
    module = session.get(TrainingModule, module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    stmt = (
        select(TrainingModule)
        .where(
            TrainingModule.project_id == module.project_id,
            TrainingModule.role == module.role,
            TrainingModule.topic == module.topic,
            TrainingModule.kind == module.kind,
        )
        .order_by(TrainingModule.version.asc())
    )

    versions = session.exec(stmt).all()
    return [training_module_to_out(m) for m in versions]