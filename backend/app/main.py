from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import BASE_DIR
from app.database import Base, engine
from app.routers import auth_routes, resume_routes

app = FastAPI(title="Resume Editor API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(resume_routes.router)


@app.on_event("startup")
def startup() -> None:
    data_dir = Path(BASE_DIR) / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    # Lightweight SQLite migration for existing local DBs (no Alembic needed for this demo)
    if str(engine.url).startswith("sqlite"):
        with engine.begin() as conn:
            cols = conn.execute(text("PRAGMA table_info(resumes)")).fetchall()
            col_names = {c[1] for c in cols} if cols else set()
            if cols and "html" not in col_names:
                conn.execute(text("ALTER TABLE resumes ADD COLUMN html TEXT"))
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
