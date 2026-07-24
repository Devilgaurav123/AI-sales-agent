"""
Lead ORM model — stores customer data uploaded by a company and tracks
call outcome status. This is the data source the auto-dialer workflow
reads from, and the record the Lead Qualification Agent's score gets
written back to.
"""
import uuid

from sqlalchemy import Boolean, Enum as SQLEnum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.common.enums import GenderEnum, LeadStatusEnum
from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Lead(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "leads"

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Optional — if the uploaded file has a gender column, it's stored here.
    # If absent, the Voice Agent falls back to guessing from full_name.
    gender: Mapped[GenderEnum | None] = mapped_column(SQLEnum(GenderEnum, name="gender_enum"), nullable=True)

    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)
    company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    status: Mapped[LeadStatusEnum] = mapped_column(
        SQLEnum(LeadStatusEnum, name="lead_status_enum"),
        default=LeadStatusEnum.PENDING,
        nullable=False,
        index=True,
    )

    lead_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)