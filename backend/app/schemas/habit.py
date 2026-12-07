from pydantic import BaseModel, ConfigDict, Field


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    icon: str = Field(default="star", max_length=32)
    color: str = Field(default="green", max_length=16)


class HabitUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=20)
    icon: str | None = Field(None, max_length=32)
    color: str | None = Field(None, max_length=16)
    sort_order: int | None = Field(None, ge=0)
    active: bool | None = None


class HabitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    icon: str
    color: str
    sort_order: int
    active: bool
