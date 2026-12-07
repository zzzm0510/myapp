from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.errors import ApiError
from app.models.family import Baby, Family, Pet
from app.models.habit import Habit
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.home import (
    HomeBaby,
    HomeBadges,
    HomeData,
    HomeFamily,
    HomeHabit,
    HomePet,
    HomeToday,
)
from app.services.checkin import (
    badge_days,
    checked_habit_ids,
    current_streak,
    get_active_bonus,
)
from app.services.family import require_membership
from app.services.pet import stage_for
from app.services.time import today_cn

router = APIRouter(tags=["home"])


@router.get("/home", response_model=ApiResponse[HomeData])
def home(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[HomeData]:
    membership = require_membership(db, current_user.id)
    family = db.get(Family, membership.family_id)
    if family is None:
        raise ApiError(400, 1002, "家庭不存在，请重新创建")

    pet = db.scalar(select(Pet).where(Pet.family_id == family.id))
    if pet is None:
        pet = Pet(family_id=family.id)
        db.add(pet)
        db.commit()
        db.refresh(pet)

    baby = db.scalar(select(Baby).where(Baby.family_id == family.id))
    habits = db.scalars(
        select(Habit)
        .where(
            Habit.family_id == family.id,
            Habit.active.is_(True),
            Habit.deleted_at.is_(None),
        )
        .order_by(Habit.sort_order, Habit.id)
    ).all()

    today = today_cn()
    checked = checked_habit_ids(db, family.id, today)
    checked_count = sum(1 for habit in habits if habit.id in checked)
    all_done = bool(habits) and checked_count == len(habits)
    bonus = get_active_bonus(db, family.id, today)
    streak = current_streak(db, family.id, today)

    stage = stage_for(pet.growth_points)
    return ApiResponse(
        data=HomeData(
            family=HomeFamily(id=family.id, name=family.name),
            baby=HomeBaby(
                name=baby.name if baby else None,
                birthday=baby.birthday.isoformat() if baby and baby.birthday else None,
                gender=baby.gender if baby else None,
            ),
            pet=HomePet(
                id=pet.id,
                name=pet.name,
                species=pet.species,
                color=pet.color,
                growth_points=pet.growth_points,
                stage=stage.level,
                stage_name=stage.name,
                next_stage_at=stage.next_points,
            ),
            today=HomeToday(
                habits=[
                    HomeHabit(
                        id=habit.id,
                        name=habit.name,
                        icon=habit.icon,
                        color=habit.color,
                        checked=habit.id in checked,
                    )
                    for habit in habits
                ],
                checked_count=checked_count,
                total_count=len(habits),
                all_done=all_done,
                bonus_granted=bonus is not None,
            ),
            badges=HomeBadges(
                current_streak=streak,
                lit=badge_days(streak),
            ),
        )
    )
