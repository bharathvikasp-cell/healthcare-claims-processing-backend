from __future__ import annotations
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class ClaimException(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "claim_exceptions"
    claim_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    reason_code: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="open", nullable=False, index=True)
    assigned_to: Mapped[Optional[str]] = mapped_column(String(36), nullable=True, index=True)
    __table_args__ = (Index("ix_exceptions_status_reason", "status", "reason_code"),)
