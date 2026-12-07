from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.habit import Checkin, DailyBonus, Habit


def active_habit_ids(db: Session, family_id: int) -> set[int]:
    rows = db.scalars(
        select(Habit.id).where(
            Habit.family_id == family_id,
            Habit.active.is_(True),
            Habit.deleted_at.is_(None),
        )
    )
    return set(rows)


def checked_habit_ids(db: Session, family_id: int, day: date) -> set[int]:
    rows = db.scalars(
        select(Checkin.habit_id).where(
            Checkin.family_id == family_id,
            Checkin.checked_date == day,
            Checkin.deleted_at.is_(None),
        )
    )
    return set(rows)


def is_all_done(db: Session, family_id: int, day: date) -> bool:
    active_ids = active_habit_ids(db, family_id)
    if not active_ids:
        return False
    return active_ids.issubset(checked_habit_ids(db, family_id, day))


def get_active_bonus(db: Session, family_id: int, day: date) -> DailyBonus | None:
    return db.scalar(
        select(DailyBonus).where(
            DailyBonus.family_id == family_id,
            DailyBonus.bonus_date == day,
            DailyBonus.deleted_at.is_(None),
        )
    )


def get_bonus_any_state(db: Session, family_id: int, day: date) -> DailyBonus | None:
    return db.scalar(
        select(DailyBonus).where(
            DailyBonus.family_id == family_id,
            DailyBonus.bonus_date == day,
        )
    )


def current_streak(db: Session, family_id: int, day: date) -> int:
    rows = db.scalars(
        select(Checkin.checked_date)
        .where(
            Checkin.family_id == family_id,
            Checkin.deleted_at.is_(None),
            Checkin.checked_date <= day,
        )
        .distinct()
    )
    dates = set(rows)
    if not dates:
        return 0

    cursor = day if day in dates else day - timedelta(days=1)
    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def badge_days(streak: int) -> list[int]:
    return [days for days in (3, 7, 14, 30) if streak >= days]
