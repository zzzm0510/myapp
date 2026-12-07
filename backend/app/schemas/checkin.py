from datetime import datetime

from pydantic import BaseModel


class CheckinCreate(BaseModel):
    habit_id: int


class CheckinGrowth(BaseModel):
    delta: int
    total: int
    stage: int
    stage_up: bool


class CheckinResult(BaseModel):
    checkin_id: int
    growth: CheckinGrowth
    all_done: bool
    bonus: int
    undo_expires_at: datetime
    already_checked: bool = False


class UndoCheckinResult(BaseModel):
    growth: CheckinGrowth
    all_done: bool
    bonus_revoked: int
