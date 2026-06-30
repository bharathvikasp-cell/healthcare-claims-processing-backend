from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Boolean, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class Provider(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "providers"
    npi: Mapped[str] = mapped_column(String(10), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    specialty: Mapped[str] = mapped_column(String(120), nullable=False)
    network_status: Mapped[str] = mapped_column(String(40), default="in_network", index=True)
    tax_id: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    claims = relationship("Claim", back_populates="provider")
    __table_args__ = (Index("ix_providers_network_active", "network_status", "is_active"),)
