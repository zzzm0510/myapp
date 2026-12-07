from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import ApiResponse


class LoginRequest(BaseModel):
    code: str = Field(min_length=1, max_length=128, description="uni.login 获取的 code")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    openid: str
    unionid: str | None = None
    nickname: str
    avatar_url: str
    created_at: datetime
    updated_at: datetime


class LoginResult(BaseModel):
    token: str
    user: UserOut
    family_id: int | None = None
    need_onboarding: bool = False


__all__ = [
    "ApiResponse",
    "LoginRequest",
    "LoginResult",
    "UserOut",
]
