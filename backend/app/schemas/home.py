from pydantic import BaseModel


class HomeFamily(BaseModel):
    id: int
    name: str


class HomeBaby(BaseModel):
    name: str | None = None
    birthday: str | None = None
    gender: int | None = None


class HomePet(BaseModel):
    id: int
    name: str
    species: str
    color: str
    growth_points: int
    stage: int
    stage_name: str
    next_stage_at: int | None = None


class HomeHabit(BaseModel):
    id: int
    name: str
    icon: str
    color: str
    checked: bool


class HomeToday(BaseModel):
    habits: list[HomeHabit]
    checked_count: int
    total_count: int
    all_done: bool
    bonus_granted: bool


class HomeBadges(BaseModel):
    current_streak: int
    lit: list[int]


class HomeData(BaseModel):
    family: HomeFamily
    baby: HomeBaby
    pet: HomePet
    today: HomeToday
    badges: HomeBadges
