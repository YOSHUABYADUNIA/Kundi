"""Dépenses: what the organization spent, recorded by the trésorier, the comptable or the president."""

from datetime import date

from fastapi import APIRouter
from sqlmodel import select

from api.auth import FINANCE_WRITE, SessionDep, UserDep, require_membership, require_roles
from api.schemas import DepenseCreateRequest, DepenseResponse
from db.models.kundi_depense import KundiDepense

from .._helpers import get_org_or_404

router = APIRouter()


@router.get("", operation_id="list_depenses", summary="Les dépenses de l'organisation")
async def list_depenses(org_id: str, user: UserDep, session: SessionDep) -> list[DepenseResponse]:
    await get_org_or_404(org_id, session)
    await require_membership(org_id, user, session)
    depenses = (
        await session.exec(select(KundiDepense).where(KundiDepense.org_id == org_id).order_by(KundiDepense.spent_at))
    ).all()
    return [DepenseResponse.model_validate(depense, from_attributes=True) for depense in reversed(depenses)]


@router.post("", operation_id="record_depense", summary="Enregistrer une dépense")
async def record_depense(org_id: str, body: DepenseCreateRequest, user: UserDep, session: SessionDep) -> DepenseResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, FINANCE_WRITE)
    row = KundiDepense(
        org_id=org_id,
        label=body.label,
        amount=body.amount,
        spent_at=body.spent_at or date.today(),
        note=body.note,
        recorded_by=user.id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return DepenseResponse.model_validate(row, from_attributes=True)
