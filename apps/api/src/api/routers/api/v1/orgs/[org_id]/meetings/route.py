"""Réunions: planned by the president, the secrétaire or the secrétaire adjoint."""

from fastapi import APIRouter
from sqlmodel import select

from api.auth import MEETING_WRITE, SessionDep, UserDep, require_membership, require_roles
from api.schemas import MeetingCreateRequest, MeetingResponse
from db.models.kundi_meeting import KundiMeeting

from .._helpers import get_org_or_404

router = APIRouter()


@router.get("", operation_id="list_meetings", summary="Les réunions de l'organisation")
async def list_meetings(org_id: str, user: UserDep, session: SessionDep) -> list[MeetingResponse]:
    await get_org_or_404(org_id, session)
    await require_membership(org_id, user, session)
    meetings = (
        await session.exec(
            select(KundiMeeting).where(KundiMeeting.org_id == org_id).order_by(KundiMeeting.scheduled_at)
        )
    ).all()
    return [MeetingResponse.model_validate(meeting, from_attributes=True) for meeting in reversed(meetings)]


@router.post("", operation_id="create_meeting", summary="Planifier une réunion")
async def create_meeting(org_id: str, body: MeetingCreateRequest, user: UserDep, session: SessionDep) -> MeetingResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, MEETING_WRITE)
    row = KundiMeeting(
        org_id=org_id,
        title=body.title.strip(),
        scheduled_at=body.scheduled_at,
        location=body.location,
        agenda=body.agenda,
        created_by=user.id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return MeetingResponse.model_validate(row, from_attributes=True)
