"""Cotisations: what the members paid, recorded by the trésorier, the comptable or the president."""

from datetime import date

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import FINANCE_WRITE, SessionDep, UserDep, require_membership, require_roles
from api.schemas import CotisationCreateRequest, CotisationResponse
from db.models.kundi_cotisation import KundiCotisation
from db.models.kundi_membership import KundiMembership

from .._helpers import get_org_or_404, name_map

router = APIRouter()

COTISATION_KINDS = ("cotisation", "don", "droit_entree")


def _row(cotisation: KundiCotisation, names: dict[str, str]) -> CotisationResponse:
    return CotisationResponse(
        id=cotisation.id,
        user_id=cotisation.user_id,
        payer_name=names.get(cotisation.user_id, "?"),
        amount=cotisation.amount,
        kind=cotisation.kind,
        period=cotisation.period,
        paid_at=cotisation.paid_at,
        note=cotisation.note,
        recorded_by=cotisation.recorded_by,
    )


@router.get("", operation_id="list_cotisations", summary="Les cotisations de l'organisation")
async def list_cotisations(org_id: str, user: UserDep, session: SessionDep) -> list[CotisationResponse]:
    await get_org_or_404(org_id, session)
    await require_membership(org_id, user, session)
    cotisations = (
        await session.exec(select(KundiCotisation).where(KundiCotisation.org_id == org_id).order_by(KundiCotisation.paid_at))
    ).all()
    names = await name_map(org_id, session)
    return [_row(cotisation, names) for cotisation in reversed(cotisations)]


@router.post("", operation_id="record_cotisation", summary="Enregistrer une cotisation")
async def record_cotisation(org_id: str, body: CotisationCreateRequest, user: UserDep, session: SessionDep) -> CotisationResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, FINANCE_WRITE)
    if body.kind not in COTISATION_KINDS:
        raise HTTPException(status_code=422, detail="Type de cotisation inconnu.")
    payer_id = body.user_id or user.id
    payer_membership = (
        await session.exec(
            select(KundiMembership).where(KundiMembership.org_id == org_id, KundiMembership.user_id == payer_id)
        )
    ).first()
    if payer_membership is None:
        raise HTTPException(status_code=404, detail="Ce membre n'appartient pas à l'organisation.")
    row = KundiCotisation(
        org_id=org_id,
        user_id=payer_id,
        amount=body.amount,
        kind=body.kind,
        period=body.period,
        paid_at=body.paid_at or date.today(),
        note=body.note,
        recorded_by=user.id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    names = await name_map(org_id, session)
    return _row(row, names)
