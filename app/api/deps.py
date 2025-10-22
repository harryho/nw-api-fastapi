from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.session import get_session
from app.models.user import User
from app.schemas.user import TokenPayload
from app.services import auth as auth_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", scopes={
    "viewer": "Read-only access",
    "manager": "Manage products and categories",
    "admin": "Full administrative access",
})


async def get_db_session() -> AsyncSession:
    async for session in get_session():
        return session
    raise RuntimeError("Session not provided")


async def get_current_user(
    security_scopes: SecurityScopes,
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> User:
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    try:
        payload = TokenPayload(**decode_token(token))
    except (ValueError, JWTError) as exc:  # pragma: no cover - handled generically
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    user = await auth_service.get_user_by_id(session, int(payload.sub))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    required_scopes = set(security_scopes.scopes)
    if required_scopes and not required_scopes.intersection(user.roles):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient scope")
    return user


CurrentUser = Annotated[User, Security(get_current_user, scopes=["viewer"])]
AdminUser = Annotated[User, Security(get_current_user, scopes=["admin"])]
ManagerUser = Annotated[User, Security(get_current_user, scopes=["manager"])]
