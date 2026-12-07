from fastapi import APIRouter, Depends
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.errors import ApiError
from app.models.family import Family, FamilyMember
from app.models.habit import Checkin
from app.models.setting import UserSetting
from app.models.user import User
from app.schemas.common import ApiResponse
from app.services.family import get_membership

router = APIRouter(prefix="/account", tags=["account"])


@router.post("/logout", response_model=ApiResponse[dict])
def logout(
    current_user: User = Depends(get_current_user),
) -> ApiResponse[dict]:
    return ApiResponse(data={})


@router.delete("", response_model=ApiResponse[dict])
def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    membership = get_membership(db, current_user.id)
    if membership is not None:
        if membership.role == "owner":
            member_count = db.scalar(
                select(func.count(FamilyMember.id)).where(
                    FamilyMember.family_id == membership.family_id
                )
            )
            if int(member_count or 0) > 1:
                raise ApiError(
                    400, 2006, "请先转让管理员或解散家庭后再注销账号"
                )

            family = db.get(Family, membership.family_id)
            if family is not None:
                db.delete(family)
                db.flush()
        else:
            db.execute(
                delete(Checkin).where(
                    Checkin.family_id == membership.family_id,
                    Checkin.user_id == current_user.id,
                )
            )
            db.delete(membership)
            db.flush()

    db.execute(delete(UserSetting).where(UserSetting.user_id == current_user.id))
    db.delete(current_user)
    db.commit()
    return ApiResponse(data={})
