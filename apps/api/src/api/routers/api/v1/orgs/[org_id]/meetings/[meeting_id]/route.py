"""One réunion: its ordre du jour, its compte-rendu, and who comes."""

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import MEETING_WRITE, SessionDep, UserDep, require_membership, require_roles
from api.schemas import AttendanceResponse, AttendanceSetRequest, MeetingResponse, MeetingUpdateRequest
from db.models.kundi_meeting import KundiMeeting, KundiMeetingAttendance

from ..._helpers import name_map

router = APIRouter()

ATTENDANCE_STATUSES = ("present", "absent", "excuse")


async def _meeting_or_404(org_id: str, meeting_id: str, session: SessionDep) -> KundiMeeting:
    meeting = (
        await session.exec(
            select(KundiMeeting).where(KundiMeeting.id == meeting_id, KundiMeeting.org_id == org_id)
        )
    ).first()
    if meeting is None:
        raise HTTPException(status_code=404, detail="Réunion introuvable.")
    return meeting


@router.patch("", operation_id="update_meeting", summary="Modifier une réunion ou écrire son compte-rendu")
async def update_meeting(
    org_id: str, meeting_id: str, body: MeetingUpdateRequest, user: UserDep, session: SessionDep
) -> MeetingResponse:
    meeting = await _meeting_or_404(org_id, meeting_id, session)
    await require_roles(org_id, user, session, MEETING_WRITE)
    if body.title is not None:
        meeting.title = body.title.strip()
    if body.scheduled_at is not None:
        meeting.scheduled_at = body.scheduled_at
    if body.location is not None:
        meeting.location = body.location
    if body.agenda is not None:
        meeting.agenda = body.agenda
    if body.minutes is not None:
        meeting.minutes = body.minutes
    session.add(meeting)
    await session.commit()
    await session.refresh(meeting)
    return MeetingResponse.model_validate(meeting, from_attributes=True)


@router.get("/presences", operation_id="list_attendance", summary="Les présences déclarées")
async def list_attendance(org_id: str, meeting_id: str, user: UserDep, session: SessionDep) -> list[AttendanceResponse]:
    await _meeting_or_404(org_id, meeting_id, session)
    await require_membership(org_id, user, session)
    answers = (
        await session.exec(
            select(KundiMeetingAttendance).where(KundiMeetingAttendance.meeting_id == meeting_id)
        )
    ).all()
    names = await name_map(org_id, session)
    return [
        AttendanceResponse(user_id=answer.user_id, full_name=names.get(answer.user_id, "?"), status=answer.status)
        for answer in answers
    ]


@router.post("/presences", operation_id="set_attendance", summary="Déclarer ma présence")
async def set_attendance(
    org_id: str, meeting_id: str, body: AttendanceSetRequest, user: UserDep, session: SessionDep
) -> AttendanceResponse:
    await _meeting_or_404(org_id, meeting_id, session)
    await require_membership(org_id, user, session)
    if body.status not in ATTENDANCE_STATUSES:
        raise HTTPException(status_code=422, detail="Statut de présence inconnu.")
    answer = (
        await session.exec(
            select(KundiMeetingAttendance).where(
                KundiMeetingAttendance.meeting_id == meeting_id, KundiMeetingAttendance.user_id == user.id
            )
        )
    ).first()
    if answer is None:
        answer = KundiMeetingAttendance(meeting_id=meeting_id, user_id=user.id, status=body.status)
    else:
        answer.status = body.status
    session.add(answer)
    await session.commit()
    return AttendanceResponse(user_id=user.id, full_name=user.full_name, status=answer.status)
