"""One organization's dashboard and its editable information."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import ORG_EDIT, SessionDep, UserDep, require_membership, require_roles
from api.schemas import DashboardResponse, MeetingResponse, OrgUpdateRequest, ProjectResponse
from db.models.kundi_cotisation import KundiCotisation
from db.models.kundi_depense import KundiDepense
from db.models.kundi_meeting import KundiMeeting
from db.models.kundi_project import KundiProject

from ..route import org_response
from ._helpers import get_org_or_404

router = APIRouter()


async def _build_dashboard(org_id: str, user: UserDep, session: SessionDep) -> DashboardResponse:
    org = await get_org_or_404(org_id, session)
    membership = await require_membership(org_id, user, session)
    org_view = await org_response(org, membership.role, session)
    cotisations = (await session.exec(select(KundiCotisation).where(KundiCotisation.org_id == org_id))).all()
    depenses = (await session.exec(select(KundiDepense).where(KundiDepense.org_id == org_id))).all()
    meetings = (
        await session.exec(
            select(KundiMeeting).where(KundiMeeting.org_id == org_id).order_by(KundiMeeting.scheduled_at)
        )
    ).all()
    projects = (await session.exec(select(KundiProject).where(KundiProject.org_id == org_id))).all()
    total_cotisations = sum(cotisation.amount for cotisation in cotisations)
    total_depenses = sum(depense.amount for depense in depenses)
    return DashboardResponse(
        org=org_view,
        balance=round(total_cotisations - total_depenses, 2),
        total_cotisations=round(total_cotisations, 2),
        total_depenses=round(total_depenses, 2),
        member_count=org_view.member_count,
        cotisation_count=len(cotisations),
        upcoming_meetings=[
            MeetingResponse.model_validate(meeting, from_attributes=True)
            for meeting in meetings
            if meeting.scheduled_at >= datetime.now(UTC)
        ][:5],
        active_projects=[
            ProjectResponse(
                id=project.id,
                title=project.title,
                description=project.description,
                status=project.status,
                due_at=project.due_at,
                created_by=project.created_by,
                member_ids=[],
            )
            for project in projects
            if project.status in ("planifie", "en_cours")
        ],
        my_role=membership.role,
    )


@router.get("", operation_id="get_org_dashboard", summary="Tableau de bord de l'organisation")
async def dashboard(org_id: str, user: UserDep, session: SessionDep) -> DashboardResponse:
    return await _build_dashboard(org_id, user, session)


@router.patch("", operation_id="update_org", summary="Modifier les informations de l'organisation")
async def update_org(org_id: str, body: OrgUpdateRequest, user: UserDep, session: SessionDep) -> DashboardResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, ORG_EDIT)
    org = await get_org_or_404(org_id, session)
    if body.name is not None:
        org.name = body.name.strip()
    if body.org_type is not None:
        if body.org_type not in ("entreprise", "association", "cooperative"):
            raise HTTPException(status_code=422, detail="Type d'organisation inconnu.")
        org.org_type = body.org_type
    if body.description is not None:
        org.description = body.description
    session.add(org)
    await session.commit()
    return await _build_dashboard(org_id, user, session)
