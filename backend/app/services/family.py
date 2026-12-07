from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models.family import FamilyMember


def get_membership(db: Session, user_id: int) -> FamilyMember | None:
    return db.scalar(select(FamilyMember).where(FamilyMember.user_id == user_id))


def require_membership(db: Session, user_id: int) -> FamilyMember:
    membership = get_membership(db, user_id)
    if membership is None:
        raise ApiError(400, 1002, "请先创建或加入家庭")
    return membership


def require_owner(db: Session, user_id: int) -> FamilyMember:
    membership = require_membership(db, user_id)
    if membership.role != "owner":
        raise ApiError(403, 2006, "仅家庭管理员可执行该操作")
    return membership
