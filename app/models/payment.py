from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Numeric, ForeignKey, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class ClaimPayment(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "claim_payments"
    claim_id: Mapped[str] = mapped_column(ForeignKey("claims.id"), nullable=False, index=True)
    payment_reference: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(40), default="simulated", nullable=False, index=True)
    claim = relationship("Claim", back_populates="payments")
    __table_args__ = (Index("ix_payments_claim_status", "claim_id", "payment_status"),)
