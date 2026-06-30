from __future__ import annotations
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class AuditLog(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "audit_logs"
    actor_user_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    __table_args__ = (Index("ix_audit_entity", "entity_type", "entity_id"),)
