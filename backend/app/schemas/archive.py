from pydantic import BaseModel


class ArchiveSummary(BaseModel):
    month: str
    pet_name: str
    pet_color: str
    stage: int
    stage_name: str
    checkins: int
    active_days: int
    longest_streak: int


class ArchiveDetail(ArchiveSummary):
    days: list[str]
    badges: list[int]
