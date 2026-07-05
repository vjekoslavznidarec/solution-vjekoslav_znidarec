import httpx
from fastapi import APIRouter, HTTPException, status

from app.clients.dummyjson_client import login_user
from app.schemas.auth import AuthenticatedUser, LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest) -> LoginResponse:
    try:
        auth_data = await login_user(
            username=login_data.username,
            password=login_data.password,
        )
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code in {400, 401}:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="DummyJSON authentication service error",
        ) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="DummyJSON authentication service unavailable",
        ) from exc

    user = AuthenticatedUser.model_validate(auth_data)

    return LoginResponse(
        access_token=auth_data["accessToken"],
        refresh_token=auth_data.get("refreshToken"),
        token_type="bearer",
        user=user,
    )
