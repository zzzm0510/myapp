from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BabyIn(BaseModel):
    name: str | None = Field(None, max_length=32)
    birthday: date | None = None
    gender: int | None = Field(None, ge=0, le=2)


class FamilyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=32)
    baby: BabyIn | None = None
    pet_name: str | None = Field(None, min_length=1, max_length=8)
    pet_color: Literal["green", "orange", "blue"] = "green"


class FamilyJoin(BaseModel):
    code: str = Field(min_length=6, max_length=8)


class PetUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=8)
    color: Literal["green", "orange", "blue"] | None = None


class TransferRequest(BaseModel):
    user_id: int


class BabyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str | None = None
    birthday: date | None = None
    gender: int | None = None


class MemberOut(BaseModel):
    user_id: int
    nickname: str
    avatar_url: str
    role: str
    joined_at: datetime


class PetOut(BaseModel):
    id: int
    name: str
    species: str
    color: str
    growth_points: int
    stage: int
    stage_name: str
    next_stage_at: int | None = None


class FamilyMe(BaseModel):
    id: int
    name: str
    role: str
    baby: BabyOut | None = None
    pet: PetOut | None = None
    members: list[MemberOut]


class InviteOut(BaseModel):
    code: str
    expires_at: datetime
