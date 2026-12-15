"""Kundi's own authentication: phone + password members, JWT sessions, role checks.

The Mistral gateway authenticates the deployment's operators; the association's members are
the app's own accounts, so the API keeps its own credential store and issues its own tokens.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import bcrypt
import jwt
from db.engine import get_engine
from db.models.kundi_membership import KundiMembership
from db.models.kundi_user import KundiUser
from env.kundi import env as kundi_env
from fastapi import Depends, HTTPException, params
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

DEV_FALLBACK_SECRET = "kundi-dev-insecure-secret"
ALGORITHM = "HS256"

PRESIDENT = "president"
VICE_PRESIDENT = "vice_president"
TRESORIER = "tresorier"
SECRETAIRE = "secretaire"
SECRETAIRE_ADJOINT = "secretaire_adjoint"
COMPTABLE = "comptable"
CONSEILLER = "conseiller"
MEMBRE = "membre"
SUIVI = "suivi"

ALL_ROLES = (
    PRESIDENT,
    VICE_PRESIDENT,
    TRESORIER,
    SECRETAIRE,
    SECRETAIRE_ADJOINT,
    COMPTABLE,
    CONSEILLER,
    MEMBRE,
    SUIVI,
)

ORG_EDIT = (PRESIDENT, SECRETAIRE)
FINANCE_WRITE = (PRESIDENT, TRESORIER, COMPTABLE)
MEETING_WRITE = (PRESIDENT, SECRETAIRE, SECRETAIRE_ADJOINT)
PROJECT_WRITE = (PRESIDENT, VICE_PRESIDENT, SECRETAIRE)
MEMBER_MANAGEMENT = (PRESIDENT,)

_bearer = HTTPBearer(auto_error=False)


def jwt_secret() -> str:
    return kundi_env.jwt_secret or DEV_FALLBACK_SECRET


def normalize_phone(phone: str) -> str:
    """One canonical form per number: no spaces, dots or dashes; the leading + kept."""
    cleaned = "".join(char for char in phone.strip() if char not in " .-()")
    return cleaned


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_token(user_id: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(days=kundi_env.jwt_lifetime_days),
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(payload, jwt_secret(), algorithm=ALGORITHM)


def decode_token(token: str) -> str:
    """The user id the token was issued for; ``401`` when it is absent, stale or forged."""
    try:
        payload: dict[str, Any] = jwt.decode(token, jwt_secret(), algorithms=[ALGORITHM])
    except jwt.PyJWTError as error:
        raise HTTPException(status_code=401, detail="Session expirée ou invalide, reconnectez-vous.") from error
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Session expirée ou invalide, reconnectez-vous.")
    return str(user_id)


async def get_session() -> AsyncSession:
    async with AsyncSession(get_engine(), expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: SessionDep,
) -> KundiUser:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Connectez-vous pour continuer.")
    user_id = decode_token(credentials.credentials)
    user = (await session.exec(select(KundiUser).where(KundiUser.id == user_id))).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Compte introuvable, reconnectez-vous.")
    return user


UserDep = Annotated[KundiUser, Depends(current_user)]

# The access rule of every authenticated group in the routers tree.
authenticated: tuple[params.Depends, ...] = (Depends(current_user),)


async def require_membership(org_id: str, user: KundiUser, session: AsyncSession) -> KundiMembership:
    membership = (
        await session.exec(
            select(KundiMembership).where(KundiMembership.org_id == org_id, KundiMembership.user_id == user.id)
        )
    ).first()
    if membership is None:
        raise HTTPException(status_code=404, detail="Vous n'êtes pas membre de cette organisation.")
    return membership


async def require_roles(org_id: str, user: KundiUser, session: AsyncSession, roles: tuple[str, ...]) -> KundiMembership:
    membership = await require_membership(org_id, user, session)
    if membership.role not in roles:
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas cette action.")
    return membership
