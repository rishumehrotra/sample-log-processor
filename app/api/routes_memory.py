# app/api/routes_memory.py

from fastapi import APIRouter

from app.agents.training_agent import training_agent
from app.models.schemas import MemoryView

router = APIRouter(tags=["memory"])


@router.get("/memories", response_model=MemoryView)
def view_memories(project_id: str, role: str):
    """
    Simple debug endpoint to peek into stored memories for a project/role.
    In real deployments, add auth or remove.
    """
    user_id = f"{project_id}:{role}"

    memories_list = []
    try:
        # Agno v2: use the Agent helper
        user_memories = training_agent.get_user_memories(user_id=user_id)
        # Each memory object has a .to_dict() helper in v2
        memories_list = [m.to_dict() for m in user_memories]
    except Exception as e:
        memories_list = [{"error": str(e)}]

    return MemoryView(user_id=user_id, memories=memories_list)