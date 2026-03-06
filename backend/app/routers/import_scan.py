import hashlib
import shutil
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Blueprint
from app import settings

router = APIRouter(prefix="/api/import", tags=["import"])


# ── Helpers ───────────────────────────────────────────────────────────────────

def sha1_of_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65_536), b""):
            h.update(chunk)
    return h.hexdigest()


# ── Response schema ───────────────────────────────────────────────────────────

class ScanEntry(BaseModel):
    original_name: str
    sha1:          Optional[str] = None
    reason:        Optional[str] = None   # populated for skipped / rejected


class ScanResult(BaseModel):
    imported: list[ScanEntry]
    skipped:  list[ScanEntry]
    rejected: list[ScanEntry]


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.post("/scan", response_model=ScanResult)
def scan_inbox(db: Session = Depends(get_db)):
    """
    Recursively scans backend/storage/blueprints/inbox (including demo/,
    wood/, steel/ subdirectories) for PDFs.

    Per file:
      - Compute SHA1
      - Store as {sha1}.pdf in processed/ to avoid collisions
      - Duplicate check: sha1 already in DB or processed/ -> skip + delete from inbox
      - On success: move file, insert DB row
      - On error:  move to rejected/ for manual inspection
    """
    imported: list[ScanEntry] = []
    skipped:  list[ScanEntry] = []
    rejected: list[ScanEntry] = []

    pdf_files = sorted(settings.BLUEPRINT_INBOX.rglob("*.pdf"))

    for pdf_path in pdf_files:
        original_name = pdf_path.name

        # ── 1. Compute hash ───────────────────────────────────────────────
        try:
            sha1 = sha1_of_file(pdf_path)
        except Exception as exc:
            dest = settings.BLUEPRINT_REJECTED / original_name
            _safe_move(pdf_path, dest)
            rejected.append(ScanEntry(
                original_name=original_name,
                reason=f"Could not hash file: {exc}",
            ))
            continue

        final_filename = f"{sha1}.pdf"
        processed_dest = settings.BLUEPRINT_PROCESSED / final_filename

        # ── 2. Duplicate check (DB or filesystem) ─────────────────────────
        existing = db.query(Blueprint).filter(Blueprint.sha1 == sha1).first()
        if existing or processed_dest.exists():
            pdf_path.unlink(missing_ok=True)
            skipped.append(ScanEntry(
                original_name=original_name,
                sha1=sha1,
                reason="Duplicate — already in library",
            ))
            continue

        # ── 3. Move to processed ──────────────────────────────────────────
        try:
            shutil.move(str(pdf_path), str(processed_dest))
        except Exception as exc:
            dest = settings.BLUEPRINT_REJECTED / original_name
            _safe_move(pdf_path, dest)
            rejected.append(ScanEntry(
                original_name=original_name,
                sha1=sha1,
                reason=f"Move failed: {exc}",
            ))
            continue

        # ── 4. Index to DB ────────────────────────────────────────────────
        try:
            bp = Blueprint(
                sha1=sha1,
                filename=final_filename,
                original_name=original_name,
            )
            db.add(bp)
            db.commit()
        except Exception as exc:
            db.rollback()
            _safe_move(processed_dest, settings.BLUEPRINT_REJECTED / final_filename)
            rejected.append(ScanEntry(
                original_name=original_name,
                sha1=sha1,
                reason=f"DB insert failed: {exc}",
            ))
            continue

        imported.append(ScanEntry(original_name=original_name, sha1=sha1))

    return ScanResult(imported=imported, skipped=skipped, rejected=rejected)


# ── Utility ───────────────────────────────────────────────────────────────────

def _safe_move(src: Path, dst: Path) -> None:
    """Move src → dst, overwriting dst if needed. Silently ignore errors."""
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
    except Exception:
        pass
