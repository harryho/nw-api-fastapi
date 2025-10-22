from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import AdminUser, get_db_session
from app.schemas.user import Token, UserCreate, UserRead
from app.services import auth as auth_service

router = APIRouter()


@router.post("/token", response_model=Token, summary="Obtain access token")
async def login_for_access_token(
    session: AsyncSession = Depends(get_db_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Token:
    user = await auth_service.authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")
    return auth_service.create_token(user)


@router.post("/register", response_model=UserRead, summary="Create user", status_code=status.HTTP_201_CREATED)
async def register_user(
    payload: UserCreate,
    _admin: AdminUser,
    session: AsyncSession = Depends(get_db_session),
) -> UserRead:
    user = await auth_service.create_user(session, payload)
    return UserRead.model_validate(user)
