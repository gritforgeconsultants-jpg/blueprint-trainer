from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import settings
from app.database import Base, engine
from app.routers import blueprints, import_scan, packs

# ── Boot ──────────────────────────────────────────────────────────────────────
settings.ensure_dirs()
Base.metadata.create_all(bind=engine)

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="Blueprint Trainer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static: serve processed PDFs at /pdfs/{sha1}.pdf ─────────────────────────
app.mount(
    "/pdfs",
    StaticFiles(directory=str(settings.BLUEPRINT_PROCESSED)),
    name="pdfs",
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(blueprints.router)
app.include_router(import_scan.router)
app.include_router(packs.router)


@app.get("/health")
def health():
    return {"status": "ok"}
