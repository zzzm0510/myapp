from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.habit import Checkin, DailyBonus
from app.services.pet import PetStage, stage_for


def month_bounds(month: str) -> tuple[date, date]:
    try:
        year_text, month_text = month.split("-")
        year = int(year_text)
        month_number = int(month_text)
        start = date(year, month_number, 1)
    except (TypeError, ValueError) as exc:
        raise ValueError("月份格式应为 YYYY-MM") from exc

    if month_number == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month_number + 1, 1)
    return start, end


def month_key(value: date) -> str:
    return f"{value.year:04d}-{value.month:02d}"


def month_label(month: str) -> str:
    year, number = month.split("-")
    return f"{year}年{int(number)}月"


def longest_streak(dates: list[date]) -> int:
    unique_dates = sorted(set(dates))
    longest = 0
    current = 0
    previous: date | None = None
    for value in unique_dates:
        if previous and value - previous == timedelta(days=1):
            current += 1
        else:
            current = 1
        longest = max(longest, current)
        previous = value
    return longest


def month_checkin_dates(
    db: Session, family_id: int, start: date, end: date
) -> list[date]:
    rows = db.scalars(
        select(Checkin.checked_date)
        .where(
            Checkin.family_id == family_id,
            Checkin.deleted_at.is_(None),
            Checkin.checked_date >= start,
            Checkin.checked_date < end,
        )
        .distinct()
        .order_by(Checkin.checked_date)
    )
    return list(rows)


def month_checkin_count(
    db: Session, family_id: int, start: date, end: date
) -> int:
    value = db.scalar(
        select(func.count(Checkin.id)).where(
            Checkin.family_id == family_id,
            Checkin.deleted_at.is_(None),
            Checkin.checked_date >= start,
            Checkin.checked_date < end,
        )
    )
    return int(value or 0)


def growth_until(db: Session, family_id: int, end: date) -> int:
    checkins = db.scalar(
        select(func.count(Checkin.id)).where(
            Checkin.family_id == family_id,
            Checkin.deleted_at.is_(None),
            Checkin.checked_date < end,
        )
    )
    bonuses = db.scalar(
        select(func.coalesce(func.sum(DailyBonus.points), 0)).where(
            DailyBonus.family_id == family_id,
            DailyBonus.deleted_at.is_(None),
            DailyBonus.bonus_date < end,
        )
    )
    return int(checkins or 0) + int(bonuses or 0)


def archive_stat(
    db: Session, family_id: int, month: str
) -> tuple[int, int, int, list[date], PetStage]:
    start, end = month_bounds(month)
    dates = month_checkin_dates(db, family_id, start, end)
    checkins = month_checkin_count(db, family_id, start, end)
    total_growth = growth_until(db, family_id, end)
    return checkins, len(dates), longest_streak(dates), dates, stage_for(total_growth)


def archive_months(db: Session, family_id: int) -> list[str]:
    rows = db.scalars(
        select(Checkin.checked_date)
        .where(
            Checkin.family_id == family_id,
            Checkin.deleted_at.is_(None),
        )
        .distinct()
    )
    return sorted({month_key(value) for value in rows}, reverse=True)


def badge_days(longest: int) -> list[int]:
    return [days for days in (3, 7, 14, 30) if longest >= days]
