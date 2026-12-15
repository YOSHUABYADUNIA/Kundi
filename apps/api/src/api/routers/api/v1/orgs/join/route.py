from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import SessionDep, UserDep
from api.schemas import JoinRequest, OrgResponse
from db.models.kundi_join_code import KundiJoinCode
from db.models.kundi_membership import KundiMembership
from db.models.kundi_organization import KundiOrganization

from ..route import org_response

router = APIRouter()


@router.post("", operation_id="join_org", summary="Rejoindre une organisation avec son code d'intégration")
async def join_org(body: JoinRequest, user: UserDep, session: SessionDep) -> OrgResponse:
    code = body.code.strip()
    join_code = (await session.exec(select(KundiJoinCode).where(KundiJoinCode.code == code))).first()
    if join_code is None:
        raise HTTPException(status_code=404, detail="Code inconnu. Demandez-le au président.")
    if join_code.used_by is not None:
        raise HTTPException(status_code=409, detail="Ce code a déjà été utilisé.")
    if join_code.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=410, detail="Ce code a expiré, demandez-en un nouveau au président.")
    existing = (
        await session.exec(
            select(KundiMembership).where(
                KundiMembership.org_id == join_code.org_id, KundiMembership.user_id == user.id
            )
        )
    ).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Vous êtes déjà membre de cette organisation.")
    membership = KundiMembership(org_id=join_code.org_id, user_id=user.id, role="membre")
    session.add(membership)
    join_code.used_by = user.id
    join_code.used_at = datetime.now(UTC)
    session.add(join_code)
    await session.commit()
    org = (
        await session.exec(select(KundiOrganization).where(KundiOrganization.id == join_code.org_id))
    ).first()
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable.")
    return await org_response(org, membership.role, session)
