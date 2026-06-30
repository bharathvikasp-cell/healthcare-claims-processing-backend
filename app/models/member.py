from datetime import date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Date, Boolean, Index
from app.models.base import Base, UUIDMixin, TimestampMixin

class Member(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "members"
    member_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    plan_code: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    coverage_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    claims = relationship("Claim", back_populates="member")
    __table_args__ = (Index("ix_members_plan_coverage", "plan_code", "coverage_active"),)
