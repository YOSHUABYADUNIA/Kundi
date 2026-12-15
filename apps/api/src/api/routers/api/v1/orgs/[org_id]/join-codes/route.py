"""Join codes: the president generates them and shares them with new members."""

from datetime import UTC, datetime, timedelta
import secrets

from fastapi import APIRouter
from sqlmodel import select

from api.auth import MEMBER_MANAGEMENT, SessionDep, UserDep, require_roles
from api.schemas import JoinCodeCreateRequest, JoinCodeResponse
from db.models.kundi_join_code import KundiJoinCode

from .._helpers import get_org_or_404

router = APIRouter()


def _code_row(code: KundiJoinCode) -> JoinCodeResponse:
    return JoinCodeResponse(code=code.code, expires_at=code.expires_at, used=code.used_by is not None)


@router.get("", operation_id="list_join_codes", summary="Les codes d'intégration actifs (président)")
async def list_join_codes(org_id: str, user: UserDep, session: SessionDep) -> list[JoinCodeResponse]:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, MEMBER_MANAGEMENT)
    now = datetime.now(UTC)
    codes = (await session.exec(select(KundiJoinCode).where(KundiJoinCode.org_id == org_id))).all()
    return [
        _code_row(code)
        for code in sorted(codes, key=lambda row: row.expires_at)
        if code.used_by is None and code.expires_at >= now
    ]


@router.post("", operation_id="create_join_code", summary="Générer un code d'intégration (président)")
async def create_join_code(
    org_id: str, body: JoinCodeCreateRequest, user: UserDep, session: SessionDep
) -> JoinCodeResponse:
    await get_org_or_404(org_id, session)
    await require_roles(org_id, user, session, MEMBER_MANAGEMENT)
    while True:
        code = f"{secrets.randbelow(1_000_000):06d}"
        taken = (await session.exec(select(KundiJoinCode).where(KundiJoinCode.code == code))).first()
        if taken is None:
            break
    row = KundiJoinCode(
        org_id=org_id,
        code=code,
        created_by=user.id,
        expires_at=datetime.now(UTC) + timedelta(days=body.days_valid),
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return _code_row(row)
