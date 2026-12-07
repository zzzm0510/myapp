from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import settings
from app.db import get_db
from app.errors import ApiError
from app.models.habit import Habit
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.habit import HabitCreate, HabitOut, HabitUpdate
from app.services.family import require_membership
from app.services.time import now_cn

router = APIRouter(prefix="/habits", tags=["habits"])


def get_family_habit(db: Session, family_id: int, habit_id: int) -> Habit:
    habit = db.scalar(
        select(Habit).where(
            Habit.id == habit_id,
            Habit.family_id == family_id,
            Habit.deleted_at.is_(None),
        )
    )
    if habit is None:
        raise ApiError(404, 2004, "习惯不存在或已删除")
    return habit


@router.get("", response_model=ApiResponse[list[HabitOut]])
def list_habits(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[list[HabitOut]]:
    membership = require_membership(db, current_user.id)
    habits = db.scalars(
        select(Habit)
        .where(
            Habit.family_id == membership.family_id,
            Habit.deleted_at.is_(None),
        )
        .order_by(Habit.sort_order, Habit.id)
    ).all()
    return ApiResponse(data=[HabitOut.model_validate(item) for item in habits])


@router.post("", response_model=ApiResponse[HabitOut])
def create_habit(
    payload: HabitCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[HabitOut]:
    membership = require_membership(db, current_user.id)
    name = payload.name.strip()
    if not name:
        raise ApiError(400, 4001, "习惯名称不能为空")

    total = db.scalar(
        select(func.count(Habit.id)).where(
            Habit.family_id == membership.family_id,
            Habit.deleted_at.is_(None),
        )
    )
    if int(total or 0) >= settings.max_habits:
        raise ApiError(400, 2003, f"最多添加 {settings.max_habits} 个习惯")

    duplicate = db.scalar(
        select(Habit.id).where(
            Habit.family_id == membership.family_id,
            Habit.name == name,
            Habit.deleted_at.is_(None),
        )
    )
    if duplicate is not None:
        raise ApiError(400, 4001, "已有同名习惯")

    max_order = db.scalar(
        select(func.max(Habit.sort_order)).where(
            Habit.family_id == membership.family_id,
            Habit.deleted_at.is_(None),
        )
    )
    habit = Habit(
        family_id=membership.family_id,
        name=name,
        icon=payload.icon,
        color=payload.color,
        sort_order=int(max_order or 0) + 1,
        active=True,
    )
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return ApiResponse(data=HabitOut.model_validate(habit))


@router.put("/{habit_id}", response_model=ApiResponse[HabitOut])
def update_habit(
    habit_id: int,
    payload: HabitUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[HabitOut]:
    membership = require_membership(db, current_user.id)
    habit = get_family_habit(db, membership.family_id, habit_id)

    changes = payload.model_dump(exclude_unset=True)
    if "name" in changes and changes["name"] is not None:
        name = changes["name"].strip()
        if not name:
            raise ApiError(400, 4001, "习惯名称不能为空")
        duplicate = db.scalar(
            select(Habit.id).where(
                Habit.family_id == membership.family_id,
                Habit.name == name,
                Habit.id != habit.id,
                Habit.deleted_at.is_(None),
            )
        )
        if duplicate is not None:
            raise ApiError(400, 4001, "已有同名习惯")
        changes["name"] = name

    for field, value in changes.items():
        if value is not None:
            setattr(habit, field, value)

    db.commit()
    db.refresh(habit)
    return ApiResponse(data=HabitOut.model_validate(habit))


@router.delete("/{habit_id}", response_model=ApiResponse[dict])
def delete_habit(
    habit_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    membership = require_membership(db, current_user.id)
    habit = get_family_habit(db, membership.family_id, habit_id)
    habit.active = False
    habit.deleted_at = now_cn()
    db.commit()
    return ApiResponse(data={})
