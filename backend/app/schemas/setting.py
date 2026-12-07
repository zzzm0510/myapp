from pydantic import BaseModel, Field


class ReminderUpdate(BaseModel):
    enabled: bool | None = None
    time: str | None = Field(
        None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$", description="HH:MM"
    )
    sound_enabled: bool | None = None


class SubscribeRequest(BaseModel):
    template_id: str = Field(min_length=1, max_length=128)


class ReminderOut(BaseModel):
    enabled: bool
    time: str
    sound_enabled: bool
    subscription_count: int
