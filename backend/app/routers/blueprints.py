from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Blueprint

router = APIRouter(prefix="/api/blueprints", tags=["blueprints"])


@router.get("/")
def list_blueprints(db: Session = Depends(get_db)):
    return db.query(Blueprint).order_by(Blueprint.created_at.desc()).all()


@router.get("/{blueprint_id}")
def get_blueprint(blueprint_id: int, db: Session = Depends(get_db)):
    bp = db.query(Blueprint).filter(Blueprint.id == blueprint_id).first()
    if not bp:
        raise HTTPException(status_code=404, detail="Blueprint not found")
    return bp
