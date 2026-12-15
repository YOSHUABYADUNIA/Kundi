"""Projets: opened by the president, the vice-président or the secrétaire."""

from fastapi import APIRouter
from sqlmodel import select

from api.auth import PROJECT_WRITE, SessionDep, UserDep, require_membership, require_roles
from api.schemas import ProjectCreateRequest, ProjectResponse
from db.models.kundi_project import KundiProject, KundiProjectMember

from .._helpers import get_org_or_404

router = APIRouter()

PROJECT_STATUSES = ("planifie", "en_cours", "termine", "suspendu")


async def project_row(project: KundiProject, session: SessionDep) -> ProjectResponse:
    rows = (
        await session.exec(select(KundiProjectMember).where(KundiProjectMember.project_id == project.id))
    ).all()
    return ProjectResponse(
        id=project.id,
        title=project.title,
        description=project.description,
        status=project.status,
        due_at=project.due_at,
        created_by=project.created_by,
        member_ids=[row.user_id for row in rows],
    )


@router.get("", operation_id="list_projects", summary="Les projets de l'organisation")
async def list_projects(org_id: str, user: UserDep, session: SessionDep) -> list[ProjectResponse]:
    await get_org_or_404(org_id, session)
    await require_membership(org_id, user, session)
    projects = (await session.exec(select(KundiProject).where(KundiProject.org_id == org_id))).all()
    return [await project_row(project, session) for project in projects]


@router.post("", operation_id="create_project", summary="Ouvrir un projet")
async def create_project(org_id: str, body: ProjectCreateRequest, user: UserDep, session: SessionDep) -> ProjectResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, PROJECT_WRITE)
    row = KundiProject(
        org_id=org_id,
        title=body.title.strip(),
        description=body.description,
        due_at=body.due_at,
        created_by=user.id,
    )
    session.add(row)
    await session.flush()
    session.add(KundiProjectMember(project_id=row.id, user_id=user.id))
    await session.commit()
    await session.refresh(row)
    return await project_row(row, session)
