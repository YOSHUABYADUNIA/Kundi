from fastapi import APIRouter
from sqlmodel import select

from api.auth import SessionDep, UserDep
from api.schemas import OrgCreateRequest, OrgResponse
from db.models.kundi_membership import KundiMembership
from db.models.kundi_organization import KundiOrganization

router = APIRouter()


async def org_response(org: KundiOrganization, role: str, session: SessionDep) -> OrgResponse:
    members = (await session.exec(select(KundiMembership).where(KundiMembership.org_id == org.id))).all()
    return OrgResponse(
        id=org.id,
        name=org.name,
        org_type=org.org_type,
        description=org.description,
        currency=org.currency,
        role=role,
        member_count=len(members),
    )


@router.get("", operation_id="list_orgs", summary="Mes organisations")
async def list_orgs(user: UserDep, session: SessionDep) -> list[OrgResponse]:
    memberships = (await session.exec(select(KundiMembership).where(KundiMembership.user_id == user.id))).all()
    orgs = []
    for membership in memberships:
        org = (
            await session.exec(select(KundiOrganization).where(KundiOrganization.id == membership.org_id))
        ).first()
        if org is not None:
            orgs.append(await org_response(org, membership.role, session))
    return orgs


@router.post("", operation_id="create_org", summary="Créer une organisation et en devenir président")
async def create_org(body: OrgCreateRequest, user: UserDep, session: SessionDep) -> OrgResponse:
    org = KundiOrganization(
        name=body.name.strip(),
        org_type=body.org_type,
        description=body.description,
        created_by=user.id,
    )
    session.add(org)
    await session.flush()
    membership = KundiMembership(org_id=org.id, user_id=user.id, role="president")
    session.add(membership)
    await session.commit()
    await session.refresh(org)
    return await org_response(org, membership.role, session)
