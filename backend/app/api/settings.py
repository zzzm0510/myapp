from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.models.setting import UserSetting
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.setting import ReminderOut, ReminderUpdate, SubscribeRequest

router = APIRouter(tags=["settings"])


def get_or_create_setting(db: Session, user_id: int) -> UserSetting:
    setting = db.scalar(select(UserSetting).where(UserSetting.user_id == user_id))
    if setting is None:
        setting = UserSetting(user_id=user_id)
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


def to_out(setting: UserSetting) -> ReminderOut:
    return ReminderOut(
        enabled=setting.reminder_enabled,
        time=setting.reminder_time,
        sound_enabled=setting.sound_enabled,
        subscription_count=setting.subscription_count,
    )


@router.get("/settings/reminder", response_model=ApiResponse[ReminderOut])
def get_reminder(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[ReminderOut]:
    setting = get_or_create_setting(db, current_user.id)
    return ApiResponse(data=to_out(setting))


@router.put("/settings/reminder", response_model=ApiResponse[ReminderOut])
def update_reminder(
    payload: ReminderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[ReminderOut]:
    setting = get_or_create_setting(db, current_user.id)

    changes = payload.model_dump(exclude_unset=True)
    if "enabled" in changes and changes["enabled"] is not None:
        setting.reminder_enabled = changes["enabled"]
    if "time" in changes and changes["time"] is not None:
        setting.reminder_time = changes["time"]
    if "sound_enabled" in changes and changes["sound_enabled"] is not None:
        setting.sound_enabled = changes["sound_enabled"]

    db.commit()
    db.refresh(setting)
    return ApiResponse(data=to_out(setting))


@router.post("/notifications/subscribe", response_model=ApiResponse[ReminderOut])
def subscribe(
    payload: SubscribeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[ReminderOut]:
    setting = get_or_create_setting(db, current_user.id)
    setting.subscription_count += 1
    setting.reminder_enabled = True
    db.commit()
    db.refresh(setting)
    return ApiResponse(data=to_out(setting))
