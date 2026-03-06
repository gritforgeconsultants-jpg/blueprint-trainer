from pathlib import Path

# ── Anchor: app/settings.py → parents[1] == backend/ ─────────────────────────
BASE_DIR = Path(__file__).resolve().parents[1]

STORAGE_DIR  = BASE_DIR / "storage"
DB_DIR       = STORAGE_DIR / "db"
DB_PATH      = DB_DIR / "app.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

BLUEPRINT_ROOT      = STORAGE_DIR / "blueprints"
BLUEPRINT_INBOX     = BLUEPRINT_ROOT / "inbox"
BLUEPRINT_PROCESSED = BLUEPRINT_ROOT / "processed"
BLUEPRINT_REJECTED  = BLUEPRINT_ROOT / "rejected"

THUMBS_DIR = STORAGE_DIR / "thumbs"

# ── Inbox sub-folders (categorised drop zones) ────────────────────────────────
INBOX_DEMO  = BLUEPRINT_INBOX / "demo"
INBOX_WOOD  = BLUEPRINT_INBOX / "wood"
INBOX_STEEL = BLUEPRINT_INBOX / "steel"


def ensure_dirs() -> None:
    """Create every required directory at startup."""
    for d in (
        DB_DIR,
        BLUEPRINT_PROCESSED,
        BLUEPRINT_REJECTED,
        THUMBS_DIR,
        INBOX_DEMO,
        INBOX_WOOD,
        INBOX_STEEL,
    ):
        d.mkdir(parents=True, exist_ok=True)
