from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Date, Numeric, ForeignKey, Integer, Text, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class Claim(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "claims"
    claim_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    provider_id: Mapped[str] = mapped_column(ForeignKey("providers.id"), nullable=False, index=True)
    member_id: Mapped[str] = mapped_column(ForeignKey("members.id"), nullable=False, index=True)
    service_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    diagnosis_code: Mapped[str] = mapped_column(String(20), nullable=False)
    procedure_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    billed_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    allowed_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="received", nullable=False, index=True)
    denial_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)
    denial_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    prior_auth_required: Mapped[bool] = mapped_column(default=False, nullable=False)
    prior_auth_number: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    provider = relationship("Provider", back_populates="claims")
    member = relationship("Member", back_populates="claims")
    lines = relationship("ClaimLine", back_populates="claim", cascade="all, delete-orphan")
    payments = relationship("ClaimPayment", back_populates="claim")
    appeals = relationship("Appeal", back_populates="claim")
    __table_args__ = (Index("ix_claims_status_service_date", "status", "service_date"), Index("ix_claims_member_status", "member_id", "status"),)

class ClaimLine(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "claim_lines"
    claim_id: Mapped[str] = mapped_column(ForeignKey("claims.id"), nullable=False, index=True)
    line_number: Mapped[int] = mapped_column(Integer, nullable=False)
    procedure_code: Mapped[str] = mapped_column(String(20), nullable=False)
    units: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    charge_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    claim = relationship("Claim", back_populates="lines")

class Appeal(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "appeals"
    claim_id: Mapped[str] = mapped_column(ForeignKey("claims.id"), nullable=False, index=True)
    submitted_by: Mapped[str] = mapped_column(String(120), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="submitted", nullable=False, index=True)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    claim = relationship("Claim", back_populates="appeals")
