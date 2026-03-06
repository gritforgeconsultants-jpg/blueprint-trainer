from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import ExercisePack

router = APIRouter(prefix="/api/packs", tags=["packs"])


class PackIn(BaseModel):
    name:         str
    blueprint_id: Optional[int] = None
    data:         str = "{}"


@router.get("/")
def list_packs(db: Session = Depends(get_db)):
    return db.query(ExercisePack).order_by(ExercisePack.created_at.desc()).all()


@router.post("/", status_code=201)
def create_pack(pack: PackIn, db: Session = Depends(get_db)):
    p = ExercisePack(**pack.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.get("/{pack_id}")
def get_pack(pack_id: int, db: Session = Depends(get_db)):
    p = db.query(ExercisePack).filter(ExercisePack.id == pack_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Pack not found")
    return p


@router.put("/{pack_id}")
def update_pack(pack_id: int, pack: PackIn, db: Session = Depends(get_db)):
    p = db.query(ExercisePack).filter(ExercisePack.id == pack_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Pack not found")
    for k, v in pack.model_dump().items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{pack_id}", status_code=204)
def delete_pack(pack_id: int, db: Session = Depends(get_db)):
    p = db.query(ExercisePack).filter(ExercisePack.id == pack_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Pack not found")
    db.delete(p)
    db.commit()
