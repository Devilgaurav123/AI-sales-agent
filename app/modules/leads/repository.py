"""
Data-access layer for the leads module. Every query is scoped to a
company_id so one company can never see or modify another company's leads.
"""
import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.enums import LeadStatusEnum
from app.modules.leads.model import Lead
from app.modules.leads.schemas import LeadCreateRequest, LeadUpdateStatusRequest


class LeadRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_lead(self, company_id: uuid.UUID, payload: LeadCreateRequest) -> Lead:
        lead = Lead(
            company_id=company_id,
            full_name=payload.full_name,
            phone_number=payload.phone_number,
            email=payload.email,
            gender=payload.gender,
            industry=payload.industry,
            company_name=payload.company_name,
            notes=payload.notes,
        )
        self.db.add(lead)
        await self.db.flush()
        await self.db.refresh(lead)
        return lead

    async def get_lead_by_id(self, company_id: uuid.UUID, lead_id: uuid.UUID) -> Lead | None:
        result = await self.db.execute(
            select(Lead).where(Lead.id == lead_id, Lead.company_id == company_id)
        )
        return result.scalar_one_or_none()

    async def list_leads(
        self,
        company_id: uuid.UUID,
        status: LeadStatusEnum | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Lead], int]:
        base_query = select(Lead).where(Lead.company_id == company_id, Lead.is_active.is_(True))
        count_query = select(func.count()).select_from(Lead).where(
            Lead.company_id == company_id, Lead.is_active.is_(True)
        )

        if status is not None:
            base_query = base_query.where(Lead.status == status)
            count_query = count_query.where(Lead.status == status)

        base_query = base_query.order_by(Lead.created_at.desc()).limit(limit).offset(offset)

        leads_result = await self.db.execute(base_query)
        count_result = await self.db.execute(count_query)

        leads = list(leads_result.scalars().all())
        total = count_result.scalar_one()
        return leads, total

    async def update_status(
        self, lead: Lead, payload: LeadUpdateStatusRequest
    ) -> Lead:
        lead.status = payload.status
        if payload.notes is not None:
            lead.notes = payload.notes
        if payload.lead_score is not None:
            lead.lead_score = payload.lead_score
        await self.db.flush()
        await self.db.refresh(lead)
        return lead

    async def get_next_pending_lead(self, company_id: uuid.UUID) -> Lead | None:
        """Used later by the auto-dialer workflow to pick the next lead
        to call."""
        result = await self.db.execute(
            select(Lead)
            .where(
                Lead.company_id == company_id,
                Lead.status == LeadStatusEnum.PENDING,
                Lead.is_active.is_(True),
            )
            .order_by(Lead.created_at.asc())
            .limit(1)
        )
        return result.scalar_one_or_none()