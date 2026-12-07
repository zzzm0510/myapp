from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.errors import ApiError
from app.models.family import Pet
from app.models.user import User
from app.schemas.archive import ArchiveDetail, ArchiveSummary
from app.schemas.common import ApiResponse
from app.services.archive import (
    archive_months,
    archive_stat,
    badge_days,
    month_bounds,
)
from app.services.family import require_membership

router = APIRouter(prefix="/archives", tags=["archives"])


def pet_snapshot(db: Session, family_id: int) -> tuple[str, str]:
    pet = db.scalar(select(Pet).where(Pet.family_id == family_id))
    if pet is None:
        return "小芽龙", "green"
    return pet.name, pet.color


@router.get("", response_model=ApiResponse[list[ArchiveSummary]])
def list_archives(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[list[ArchiveSummary]]:
    membership = require_membership(db, current_user.id)
    pet_name, pet_color = pet_snapshot(db, membership.family_id)

    result: list[ArchiveSummary] = []
    for month in archive_months(db, membership.family_id):
        checkins, active_days, longest, _, stage = archive_stat(
            db, membership.family_id, month
        )
        result.append(
            ArchiveSummary(
                month=month,
                pet_name=pet_name,
                pet_color=pet_color,
                stage=stage.level,
                stage_name=stage.name,
                checkins=checkins,
                active_days=active_days,
                longest_streak=longest,
            )
        )
    return ApiResponse(data=result)


@router.get("/{month}", response_model=ApiResponse[ArchiveDetail])
def archive_detail(
    month: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[ArchiveDetail]:
    membership = require_membership(db, current_user.id)
    try:
        month_bounds(month)
    except ValueError as exc:
        raise ApiError(400, 4001, "月份格式应为 YYYY-MM") from exc

    checkins, active_days, longest, dates, stage = archive_stat(
        db, membership.family_id, month
    )
    if checkins == 0:
        raise ApiError(404, 2007, "该月暂无记录")

    pet_name, pet_color = pet_snapshot(db, membership.family_id)
    return ApiResponse(
        data=ArchiveDetail(
            month=month,
            pet_name=pet_name,
            pet_color=pet_color,
            stage=stage.level,
            stage_name=stage.name,
            checkins=checkins,
            active_days=active_days,
            longest_streak=longest,
            days=[value.isoformat() for value in dates],
            badges=badge_days(longest),
        )
    )
