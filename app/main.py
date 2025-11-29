from fastapi import FastAPI

from app.db import init_db
from app.api.routes_notes import router as notes_router
from app.api.routes_modules import router as modules_router
from app.api.routes_kb import router as kb_router
from app.api.routes_memory import router as memory_router


app = FastAPI(
    title="Recurring Meeting → Training Modules",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


# Attach routers
app.include_router(notes_router)
app.include_router(modules_router)
app.include_router(kb_router)
app.include_router(memory_router)