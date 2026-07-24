"""
Pydantic v2 request/response schemas for the leads module.
"""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.common.enums import GenderEnum, LeadStatusEnum


class LeadCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    phone_number: str = Field(min_length=7, max_length=20)
    email: EmailStr | None = None
    gender: GenderEnum | None = None
    industry: str | None = None
    company_name: str | None = None
    notes: str | None = None


class LeadUpdateStatusRequest(BaseModel):
    status: LeadStatusEnum
    notes: str | None = None
    lead_score: int | None = Field(default=None, ge=0, le=100)


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    company_id: uuid.UUID
    full_name: str
    phone_number: str
    email: str | None
    gender: GenderEnum | None
    industry: str | None
    company_name: str | None
    status: LeadStatusEnum
    lead_score: int | None
    notes: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class LeadListResponse(BaseModel):
    total: int
    leads: list[LeadResponse]