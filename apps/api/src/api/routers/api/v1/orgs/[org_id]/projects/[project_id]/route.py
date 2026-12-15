"""One projet: its progress, and the members who work on it."""

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import PROJECT_WRITE, SessionDep, UserDep, require_roles
from api.schemas import ProjectMemberRequest, ProjectResponse, ProjectUpdateRequest
from db.models.kundi_membership import KundiMembership
from db.models.kundi_project import KundiProject, KundiProjectMember

from ..route import project_row

router = APIRouter()


async def _project_or_404(org_id: str, project_id: str, session: SessionDep) -> KundiProject:
    project = (
        await session.exec(
            select(KundiProject).where(KundiProject.id == project_id, KundiProject.org_id == org_id)
        )
    ).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable.")
    return project


@router.patch("", operation_id="update_project", summary="Modifier un projet")
async def update_project(
    org_id: str, project_id: str, body: ProjectUpdateRequest, user: UserDep, session: SessionDep
) -> ProjectResponse:
    project = await _project_or_404(org_id, project_id, session)
    await require_roles(org_id, user, session, PROJECT_WRITE)
    if body.title is not None:
        project.title = body.title.strip()
    if body.description is not None:
        project.description = body.description
    if body.status is not None:
        if body.status not in ("planifie", "en_cours", "termine", "suspendu"):
            raise HTTPException(status_code=422, detail="Statut de projet inconnu.")
        project.status = body.status
    if body.due_at is not None:
        project.due_at = body.due_at
    session.add(project)
    await session.commit()
    await session.refresh(project)
    return await project_row(project, session)


@router.post("/membres", operation_id="add_project_member", summary="Affecter un membre au projet")
async def add_project_member(
    org_id: str, project_id: str, body: ProjectMemberRequest, user: UserDep, session: SessionDep
) -> ProjectResponse:
    project = await _project_or_404(org_id, project_id, session)
    await require_roles(org_id, user, session, PROJECT_WRITE)
    membership = (
        await session.exec(
            select(KundiMembership).where(KundiMembership.org_id == org_id, KundiMembership.user_id == body.user_id)
        )
    ).first()
    if membership is None:
        raise HTTPException(status_code=404, detail="Ce membre n'appartient pas à l'organisation.")
    existing = (
        await session.exec(
            select(KundiProjectMember).where(
                KundiProjectMember.project_id == project_id, KundiProjectMember.user_id == body.user_id
            )
        )
    ).first()
    if existing is None:
        session.add(KundiProjectMember(project_id=project_id, user_id=body.user_id))
        await session.commit()
    return await project_row(project, session)


@router.delete("/membres", operation_id="remove_project_member", summary="Retirer un membre du projet")
async def remove_project_member(
    org_id: str, project_id: str, body: ProjectMemberRequest, user: UserDep, session: SessionDep
) -> ProjectResponse:
    project = await _project_or_404(org_id, project_id, session)
    await require_roles(org_id, user, session, PROJECT_WRITE)
    existing = (
        await session.exec(
            select(KundiProjectMember).where(
                KundiProjectMember.project_id == project_id, KundiProjectMember.user_id == body.user_id
            )
        )
    ).first()
    if existing is not None:
        await session.delete(existing)
        await session.commit()
    return await project_row(project, session)
