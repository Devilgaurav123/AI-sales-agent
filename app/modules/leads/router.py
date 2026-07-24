"""
Leads module HTTP routes. Every route requires authentication and scopes
data to the authenticated user's company — never trusts a client-supplied
company_id.
"""
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.enums import LeadStatusEnum
from app.database.dependencies import get_db
from app.modules.auth.model import User
from app.modules.auth.security import get_current_user
from app.modules.leads.schemas import (
    LeadCreateRequest,
    LeadListResponse,
    LeadResponse,
    LeadUpdateStatusRequest,
)
from app.modules.leads.service import LeadService

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(
    payload: LeadCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadResponse:
    return await LeadService(db).create_lead(current_user.company_id, payload)


@router.get("", response_model=LeadListResponse)
async def list_leads(
    status_filter: LeadStatusEnum | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadListResponse:
    return await LeadService(db).list_leads(current_user.company_id, status_filter, limit, offset)


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadResponse:
    return await LeadService(db).get_lead(current_user.company_id, lead_id)


@router.patch("/{lead_id}/status", response_model=LeadResponse)
async def update_lead_status(
    lead_id: uuid.UUID,
    payload: LeadUpdateStatusRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> LeadResponse:
    return await LeadService(db).update_status(current_user.company_id, lead_id, payload)