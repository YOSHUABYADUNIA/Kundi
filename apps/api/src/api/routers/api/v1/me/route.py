from fastapi import APIRouter, HTTPException

from api.auth import SessionDep, UserDep, hash_password, verify_password
from api.schemas import MeUpdateRequest, UserResponse

router = APIRouter()


@router.get("", operation_id="me", summary="Mon profil")
async def me(user: UserDep) -> UserResponse:
    return UserResponse.model_validate(user, from_attributes=True)


@router.patch("", operation_id="update_me", summary="Modifier mon profil ou mon mot de passe")
async def update_me(body: MeUpdateRequest, user: UserDep, session: SessionDep) -> UserResponse:
    if body.full_name is not None:
        user.full_name = body.full_name.strip()
    if body.new_password is not None:
        if body.current_password is None or not verify_password(body.current_password, user.password_hash):
            raise HTTPException(status_code=403, detail="Mot de passe actuel incorrect.")
        user.password_hash = hash_password(body.new_password)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return UserResponse.model_validate(user, from_attributes=True)
