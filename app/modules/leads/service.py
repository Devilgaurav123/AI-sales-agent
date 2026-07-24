"""
Business logic for the leads module.
"""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.enums import LeadStatusEnum
from app.core.logger import logger
from app.modules.leads.repository import LeadRepository
from app.modules.leads.schemas import (
    LeadCreateRequest,
    LeadListResponse,
    LeadResponse,
    LeadUpdateStatusRequest,
)
from app.modules.leads.utils import LeadNotFoundError


class LeadService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repository = LeadRepository(db)

    async def create_lead(self, company_id: uuid.UUID, payload: LeadCreateRequest) -> LeadResponse:
        lead = await self.repository.create_lead(company_id, payload)
        await self.db.commit()
        logger.info(f"New lead created: {lead.full_name} (company_id={company_id})")
        return LeadResponse.model_validate(lead)

    async def get_lead(self, company_id: uuid.UUID, lead_id: uuid.UUID) -> LeadResponse:
        lead = await self.repository.get_lead_by_id(company_id, lead_id)
        if lead is None:
            raise LeadNotFoundError()
        return LeadResponse.model_validate(lead)

    async def list_leads(
        self,
        company_id: uuid.UUID,
        status: LeadStatusEnum | None,
        limit: int,
        offset: int,
    ) -> LeadListResponse:
        leads, total = await self.repository.list_leads(company_id, status, limit, offset)
        return LeadListResponse(total=total, leads=[LeadResponse.model_validate(lead) for lead in leads])

    async def update_status(
        self, company_id: uuid.UUID, lead_id: uuid.UUID, payload: LeadUpdateStatusRequest
    ) -> LeadResponse:
        lead = await self.repository.get_lead_by_id(company_id, lead_id)
        if lead is None:
            raise LeadNotFoundError()

        updated_lead = await self.repository.update_status(lead, payload)
        await self.db.commit()
        logger.info(f"Lead {lead_id} status updated to '{payload.status.value}'")
        return LeadResponse.model_validate(updated_lead)