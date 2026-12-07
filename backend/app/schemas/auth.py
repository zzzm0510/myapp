from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 0
    message: str = "ok"
    data: T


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
