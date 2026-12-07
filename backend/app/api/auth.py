from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db import get_db
from app.models.family import FamilyMember
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResult, UserOut
from app.schemas.common import ApiResponse
from app.security import create_access_token
from app.services.wechat import code_to_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=ApiResponse[LoginResult])
async def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> ApiResponse[LoginResult]:
    session = await code_to_session(payload.code)
    openid = session["openid"]
    unionid = session.get("unionid")

    user = db.scalar(select(User).where(User.openid == openid))
    if user is None:
        user = User(openid=openid, unionid=unionid)
        db.add(user)
        db.commit()
        db.refresh(user)
    elif unionid and not user.unionid:
        user.unionid = unionid
        db.commit()
        db.refresh(user)

    membership = db.scalar(
        select(FamilyMember).where(FamilyMember.user_id == user.id)
    )
    token = create_access_token(user.id)
    return ApiResponse(
        data=LoginResult(
            token=token,
            user=UserOut.model_validate(user),
            family_id=membership.family_id if membership else None,
            need_onboarding=membership is None,
        )
    )


@router.get("/me", response_model=ApiResponse[UserOut])
def me(current_user: User = Depends(get_current_user)) -> ApiResponse[UserOut]:
    return ApiResponse(data=UserOut.model_validate(current_user))
