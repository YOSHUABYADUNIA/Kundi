"""The organization's members, and the roles the president gives them."""

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import ALL_ROLES, MEMBER_MANAGEMENT, SessionDep, UserDep, require_membership, require_roles
from api.schemas import MemberResponse, MemberRoleUpdateRequest
from db.models.kundi_membership import KundiMembership
from db.models.kundi_user import KundiUser

from .._helpers import ROLE_ORDER, get_org_or_404

router = APIRouter()


@router.get("", operation_id="list_members", summary="Les membres de l'organisation")
async def list_members(org_id: str, user: UserDep, session: SessionDep) -> list[MemberResponse]:
    await get_org_or_404(org_id, session)
    await require_membership(org_id, user, session)
    memberships = (await session.exec(select(KundiMembership).where(KundiMembership.org_id == org_id))).all()
    members: list[MemberResponse] = []
    for membership in memberships:
        member_user = (
            await session.exec(select(KundiUser).where(KundiUser.id == membership.user_id))
        ).first()
        if member_user is None:
            continue
        members.append(
            MemberResponse(
                user_id=member_user.id,
                full_name=member_user.full_name,
                phone=member_user.phone,
                role=membership.role,
                joined_at=membership.joined_at,
            )
        )
    members.sort(key=lambda member: (ROLE_ORDER.get(member.role, 99), member.full_name.casefold()))
    return members


@router.patch("", operation_id="set_member_role", summary="Donner un rôle à un membre (président)")
async def set_member_role(org_id: str, body: MemberRoleUpdateRequest, user: UserDep, session: SessionDep) -> MemberResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, MEMBER_MANAGEMENT)
    if body.role not in ALL_ROLES:
        raise HTTPException(status_code=422, detail="Rôle inconnu.")
    membership = (
        await session.exec(
            select(KundiMembership).where(KundiMembership.org_id == org_id, KundiMembership.user_id == body.user_id)
        )
    ).first()
    if membership is None:
        raise HTTPException(status_code=404, detail="Ce membre n'appartient pas à l'organisation.")
    membership.role = body.role
    session.add(membership)
    await session.commit()
    member_user = (await session.exec(select(KundiUser).where(KundiUser.id == body.user_id))).first()
    if member_user is None:
        raise HTTPException(status_code=404, detail="Membre introuvable.")
    return MemberResponse(
        user_id=member_user.id,
        full_name=member_user.full_name,
        phone=member_user.phone,
        role=membership.role,
        joined_at=membership.joined_at,
    )
