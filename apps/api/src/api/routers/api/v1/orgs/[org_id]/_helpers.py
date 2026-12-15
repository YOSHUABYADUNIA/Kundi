"""One organization: dashboard, edition, members, finance, meetings and projects.

Every module here inherits the authenticated rule of `v1/orgs`; each handler additionally
checks that the caller is a member, and that their role allows the action.
"""

from fastapi import HTTPException
from sqlmodel import select

from api.auth import SessionDep
from db.models.kundi_membership import KundiMembership
from db.models.kundi_organization import KundiOrganization
from db.models.kundi_user import KundiUser


async def get_org_or_404(org_id: str, session: SessionDep) -> KundiOrganization:
    org = (await session.exec(select(KundiOrganization).where(KundiOrganization.id == org_id))).first()
    if org is None:
        raise HTTPException(status_code=404, detail="Organisation introuvable.")
    return org


async def name_map(org_id: str, session: SessionDep) -> dict[str, str]:
    memberships = (await session.exec(select(KundiMembership).where(KundiMembership.org_id == org_id))).all()
    users: dict[str, str] = {}
    for membership in memberships:
        user = (await session.exec(select(KundiUser).where(KundiUser.id == membership.user_id))).first()
        if user is not None:
            users[user.id] = user.full_name
    return users


ROLE_ORDER = {
    "president": 0,
    "vice_president": 1,
    "tresorier": 2,
    "secretaire": 3,
    "secretaire_adjoint": 4,
    "comptable": 5,
    "conseiller": 6,
    "membre": 7,
    "suivi": 8,
}
