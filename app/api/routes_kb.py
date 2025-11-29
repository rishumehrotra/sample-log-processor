from typing import List, Dict, Tuple

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.models.db_models import TrainingModule
from app.models.schemas import KBGroupOut, TrainingModuleOut
from app.services.utils import training_module_to_out

router = APIRouter(tags=["knowledge-base"])


@router.get("/kb", response_model=List[KBGroupOut])
def knowledge_base(session: Session = Depends(get_session)):
    stmt = select(TrainingModule).where(TrainingModule.is_latest == True)  # noqa: E712
    modules = session.exec(stmt).all()

    buckets: Dict[Tuple[str, str], Dict[str, List[TrainingModuleOut]]] = {}

    for m in modules:
        key = (m.project_id, m.role)
        topic_dict = buckets.setdefault(key, {})
        topic_list = topic_dict.setdefault(m.topic, [])
        topic_list.append(training_module_to_out(m))

    out: List[KBGroupOut] = []
    for (project_id, role), topics in buckets.items():
        out.append(
            KBGroupOut(
                project_id=project_id,
                role=role,
                topics=topics,
            )
        )
    return out