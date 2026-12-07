from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import settings
from app.db import get_db
from app.errors import ApiError
from app.models.family import Pet
from app.models.habit import Checkin, DailyBonus, Habit
from app.models.user import User
from app.schemas.checkin import (
    CheckinCreate,
    CheckinGrowth,
    CheckinResult,
    UndoCheckinResult,
)
from app.schemas.common import ApiResponse
from app.services.checkin import (
    get_active_bonus,
    get_bonus_any_state,
    is_all_done,
)
from app.services.family import require_membership
from app.services.pet import stage_for
from app.services.time import now_cn, today_cn, with_cn_tz

router = APIRouter(prefix="/checkins", tags=["checkins"])


def ensure_pet(db: Session, family_id: int) -> Pet:
    pet = db.scalar(
        select(Pet).where(Pet.family_id == family_id).with_for_update()
    )
    if pet is None:
        pet = Pet(family_id=family_id)
        db.add(pet)
        db.flush()
    return pet


@router.post("", response_model=ApiResponse[CheckinResult])
def create_checkin(
    payload: CheckinCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[CheckinResult]:
    membership = require_membership(db, current_user.id)
    habit = db.scalar(
        select(Habit).where(
            Habit.id == payload.habit_id,
            Habit.family_id == membership.family_id,
            Habit.deleted_at.is_(None),
        )
    )
    if habit is None:
        raise ApiError(404, 2004, "习惯不存在")
    if not habit.active:
        raise ApiError(400, 2003, "该习惯已停用")

    today = today_cn()
    pet = ensure_pet(db, membership.family_id)
    existing = db.scalar(
        select(Checkin).where(
            Checkin.family_id == membership.family_id,
            Checkin.habit_id == habit.id,
            Checkin.checked_date == today,
            Checkin.deleted_at.is_(None),
        )
    )
    if existing is not None:
        stage = stage_for(pet.growth_points)
        return ApiResponse(
            data=CheckinResult(
                checkin_id=existing.id,
                growth=CheckinGrowth(
                    delta=0,
                    total=pet.growth_points,
                    stage=stage.level,
                    stage_up=False,
                ),
                all_done=is_all_done(db, membership.family_id, today),
                bonus=0,
                undo_expires_at=with_cn_tz(
                    existing.checked_at + timedelta(seconds=settings.undo_seconds)
                ),
                already_checked=True,
            )
        )

    before_stage = stage_for(pet.growth_points).level
    now = now_cn()
    checkin = Checkin(
        family_id=membership.family_id,
        user_id=current_user.id,
        habit_id=habit.id,
        checked_date=today,
        checked_at=now,
    )
    db.add(checkin)
    pet.growth_points += 1
    db.flush()

    all_done = is_all_done(db, membership.family_id, today)
    bonus_points = 0
    if all_done:
        bonus = get_bonus_any_state(db, membership.family_id, today)
        if bonus is None:
            db.add(
                DailyBonus(
                    family_id=membership.family_id,
                    bonus_date=today,
                    points=1,
                )
            )
            bonus_points = 1
        elif bonus.deleted_at is not None:
            bonus.deleted_at = None
            bonus_points = bonus.points

    if bonus_points:
        pet.growth_points += bonus_points

    db.commit()
    db.refresh(pet)

    after_stage = stage_for(pet.growth_points).level
    return ApiResponse(
        data=CheckinResult(
            checkin_id=checkin.id,
            growth=CheckinGrowth(
                delta=1 + bonus_points,
                total=pet.growth_points,
                stage=after_stage,
                stage_up=after_stage > before_stage,
            ),
            all_done=all_done,
            bonus=bonus_points,
            undo_expires_at=with_cn_tz(
                now + timedelta(seconds=settings.undo_seconds)
            ),
            already_checked=False,
        )
    )


@router.delete("/{checkin_id}", response_model=ApiResponse[UndoCheckinResult])
def undo_checkin(
    checkin_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[UndoCheckinResult]:
    membership = require_membership(db, current_user.id)
    checkin = db.scalar(
        select(Checkin)
        .where(
            Checkin.id == checkin_id,
            Checkin.family_id == membership.family_id,
        )
        .with_for_update()
    )
    if checkin is None:
        raise ApiError(404, 2005, "打卡记录不存在")
    if checkin.user_id != current_user.id:
        raise ApiError(403, 2006, "只能撤销自己的打卡")
    if checkin.deleted_at is not None:
        raise ApiError(400, 2005, "该打卡已撤销")

    today = today_cn()
    if checkin.checked_date != today:
        raise ApiError(400, 2005, "只能撤销今日打卡")

    now = now_cn()
    elapsed = (now - checkin.checked_at).total_seconds()
    if elapsed > settings.undo_seconds:
        raise ApiError(400, 2005, "已超过撤销时间")

    pet = ensure_pet(db, membership.family_id)
    before_stage = stage_for(pet.growth_points).level

    checkin.deleted_at = now
    db.flush()

    all_done = is_all_done(db, membership.family_id, today)
    bonus_revoked = 0
    bonus = get_active_bonus(db, membership.family_id, today)
    if bonus is not None and not all_done:
        bonus.deleted_at = now
        bonus_revoked = bonus.points

    pet.growth_points = max(0, pet.growth_points - 1 - bonus_revoked)
    db.commit()
    db.refresh(pet)

    after_stage = stage_for(pet.growth_points).level
    return ApiResponse(
        data=UndoCheckinResult(
            growth=CheckinGrowth(
                delta=-(1 + bonus_revoked),
                total=pet.growth_points,
                stage=after_stage,
                stage_up=after_stage > before_stage,
            ),
            all_done=all_done,
            bonus_revoked=bonus_revoked,
        )
    )
