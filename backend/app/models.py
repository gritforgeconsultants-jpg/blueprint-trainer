from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func

from app.database import Base


class Blueprint(Base):
    __tablename__ = "blueprints"

    id            = Column(Integer, primary_key=True, index=True)
    sha1          = Column(String(40), unique=True, nullable=False, index=True)
    filename      = Column(String, nullable=False)        # {sha1}.pdf
    original_name = Column(String, nullable=False)
    uploaded_at   = Column(DateTime, nullable=True)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())


class ExercisePack(Base):
    __tablename__ = "exercise_packs"

    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String, nullable=False)
    blueprint_id = Column(Integer, nullable=True)         # FK optional
    data         = Column(Text, nullable=False)           # JSON blob
    created_at   = Column(DateTime(timezone=True), server_default=func.now())
    updated_at   = Column(DateTime(timezone=True), onupdate=func.now())
