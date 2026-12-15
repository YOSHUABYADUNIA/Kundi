from fastapi import APIRouter, HTTPException
from sqlmodel import select

from api.auth import create_token, hash_password, normalize_phone, verify_password
from api.schemas import AuthRequest, RegisterRequest, TokenResponse, UserResponse
from db.models.kundi_user import KundiUser

from api.auth import SessionDep

router = APIRouter()


def _validate_phone(phone: str) -> str:
    normalized = normalize_phone(phone)
    digits = sum(1 for char in normalized if char.isdigit())
    if digits < 6 or len(normalized) - digits > 1:
        raise HTTPException(status_code=422, detail="Numéro de téléphone invalide.")
    return normalized


@router.post("/register", operation_id="register", summary="Créer un compte avec un numéro de téléphone")
async def register(body: RegisterRequest, session: SessionDep) -> TokenResponse:
    phone = _validate_phone(body.phone)
    existing = (await session.exec(select(KundiUser).where(KundiUser.phone == phone))).first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Ce numéro est déjà inscrit, connectez-vous.")
    user = KundiUser(
        phone=phone,
        password_hash=hash_password(body.password),
        full_name=body.full_name.strip(),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return TokenResponse(token=create_token(user.id), user=UserResponse.model_validate(user, from_attributes=True))


@router.post("/login", operation_id="login", summary="Se connecter avec son numéro et son mot de passe")
async def login(body: AuthRequest, session: SessionDep) -> TokenResponse:
    phone = normalize_phone(body.phone)
    user = (await session.exec(select(KundiUser).where(KundiUser.phone == phone))).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Numéro ou mot de passe incorrect.")
    return TokenResponse(token=create_token(user.id), user=UserResponse.model_validate(user, from_attributes=True))
