import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import settings
from app.db import get_db
from app.errors import ApiError
from app.models.family import Baby, Family, FamilyMember, InviteCode, Pet
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.family import (
    BabyIn,
    BabyOut,
    FamilyCreate,
    FamilyJoin,
    FamilyMe,
    InviteOut,
    MemberOut,
    PetOut,
    PetUpdate,
    TransferRequest,
)
from app.services.family import require_membership, require_owner
from app.services.pet import stage_for
from app.services.time import now_cn, with_cn_tz

router = APIRouter(prefix="/families", tags=["families"])

INVITE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def pet_out(pet: Pet) -> PetOut:
    stage = stage_for(pet.growth_points)
    return PetOut(
        id=pet.id,
        name=pet.name,
        species=pet.species,
        color=pet.color,
        growth_points=pet.growth_points,
        stage=stage.level,
        stage_name=stage.name,
        next_stage_at=stage.next_points,
    )


def build_family_me(db: Session, family: Family, user_id: int) -> FamilyMe:
    membership = db.scalar(
        select(FamilyMember).where(
            FamilyMember.family_id == family.id,
            FamilyMember.user_id == user_id,
        )
    )
    if membership is None:
        raise ApiError(403, 2006, "你不是该家庭成员")

    baby = db.scalar(select(Baby).where(Baby.family_id == family.id))
    pet = db.scalar(select(Pet).where(Pet.family_id == family.id))
    rows = db.execute(
        select(FamilyMember, User)
        .join(User, User.id == FamilyMember.user_id)
        .where(FamilyMember.family_id == family.id)
        .order_by(FamilyMember.joined_at)
    ).all()
    members = [
        MemberOut(
            user_id=user.id,
            nickname=user.nickname or "微信用户",
            avatar_url=user.avatar_url or "",
            role=member.role,
            joined_at=member.joined_at,
        )
        for member, user in rows
    ]
    return FamilyMe(
        id=family.id,
        name=family.name,
        role=membership.role,
        baby=BabyOut.model_validate(baby) if baby else None,
        pet=pet_out(pet) if pet else None,
        members=members,
    )


@router.post("", response_model=ApiResponse[FamilyMe])
def create_family(
    payload: FamilyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[FamilyMe]:
    existing = db.scalar(
        select(FamilyMember).where(FamilyMember.user_id == current_user.id)
    )
    if existing is not None:
        raise ApiError(409, 2001, "你已经在一个家庭中")

    name = payload.name.strip()
    if not name:
        raise ApiError(400, 4001, "家庭名称不能为空")

    family = Family(name=name, created_by=current_user.id)
    db.add(family)
    db.flush()

    db.add(
        FamilyMember(family_id=family.id, user_id=current_user.id, role="owner")
    )
    pet_name = (payload.pet_name or "").strip() or "小绿"
    db.add(
        Pet(
            family_id=family.id,
            name=pet_name,
            color=payload.pet_color,
        )
    )
    if payload.baby is not None:
        db.add(
            Baby(
                family_id=family.id,
                name=payload.baby.name,
                birthday=payload.baby.birthday,
                gender=payload.baby.gender,
            )
        )

    db.commit()
    db.refresh(family)
    return ApiResponse(data=build_family_me(db, family, current_user.id))


@router.post("/join", response_model=ApiResponse[FamilyMe])
def join_family(
    payload: FamilyJoin,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[FamilyMe]:
    if db.scalar(select(FamilyMember).where(FamilyMember.user_id == current_user.id)):
        raise ApiError(409, 2001, "你已经在一个家庭中")

    code = payload.code.strip().upper()
    invite = db.scalar(
        select(InviteCode)
        .where(InviteCode.code == code, InviteCode.used_at.is_(None))
        .with_for_update()
    )
    if invite is None or invite.expires_at <= now_cn():
        raise ApiError(400, 2002, "邀请码无效或已过期")

    family = db.get(Family, invite.family_id)
    if family is None:
        raise ApiError(404, 2004, "家庭不存在")

    db.add(FamilyMember(family_id=family.id, user_id=current_user.id, role="member"))
    invite.used_at = now_cn()
    invite.used_by = current_user.id
    db.commit()
    db.refresh(family)
    return ApiResponse(data=build_family_me(db, family, current_user.id))


@router.get("/me", response_model=ApiResponse[FamilyMe])
def family_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[FamilyMe]:
    membership = require_membership(db, current_user.id)
    family = db.get(Family, membership.family_id)
    if family is None:
        raise ApiError(400, 1002, "家庭不存在，请重新创建")
    return ApiResponse(data=build_family_me(db, family, current_user.id))


@router.put("/me/baby", response_model=ApiResponse[BabyOut])
def update_baby(
    payload: BabyIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[BabyOut]:
    membership = require_membership(db, current_user.id)
    baby = db.scalar(select(Baby).where(Baby.family_id == membership.family_id))
    if baby is None:
        baby = Baby(family_id=membership.family_id)
        db.add(baby)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(baby, field, value)

    db.commit()
    db.refresh(baby)
    return ApiResponse(data=BabyOut.model_validate(baby))


@router.put("/me/pet", response_model=ApiResponse[PetOut])
def update_pet(
    payload: PetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[PetOut]:
    membership = require_membership(db, current_user.id)
    pet = db.scalar(select(Pet).where(Pet.family_id == membership.family_id))
    if pet is None:
        pet = Pet(family_id=membership.family_id)
        db.add(pet)

    changes = payload.model_dump(exclude_unset=True)
    if "name" in changes and changes["name"] is not None:
        changes["name"] = changes["name"].strip()
        if not changes["name"]:
            raise ApiError(400, 4001, "宠物名称不能为空")
    for field, value in changes.items():
        if value is not None:
            setattr(pet, field, value)

    db.commit()
    db.refresh(pet)
    return ApiResponse(data=pet_out(pet))


@router.post("/invites", response_model=ApiResponse[InviteOut])
def create_invite(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[InviteOut]:
    membership = require_owner(db, current_user.id)

    code = ""
    for _ in range(10):
        candidate = "".join(secrets.choice(INVITE_ALPHABET) for _ in range(6))
        exists = db.scalar(select(InviteCode.id).where(InviteCode.code == candidate))
        if exists is None:
            code = candidate
            break
    if not code:
        raise ApiError(500, 5001, "邀请码生成失败，请重试")

    expires_at = now_cn() + timedelta(hours=settings.invite_expire_hours)
    db.add(
        InviteCode(
            family_id=membership.family_id,
            code=code,
            created_by=current_user.id,
            expires_at=expires_at,
        )
    )
    db.commit()
    return ApiResponse(
        data=InviteOut(code=code, expires_at=with_cn_tz(expires_at))
    )


@router.delete("/members/{user_id}", response_model=ApiResponse[dict])
def remove_member(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    membership = require_owner(db, current_user.id)
    if user_id == current_user.id:
        raise ApiError(400, 4001, "不能移除自己")

    target = db.scalar(
        select(FamilyMember).where(
            FamilyMember.family_id == membership.family_id,
            FamilyMember.user_id == user_id,
        )
    )
    if target is None:
        raise ApiError(404, 2004, "该成员不在家庭中")

    db.delete(target)
    db.commit()
    return ApiResponse(data={})


@router.post("/transfer", response_model=ApiResponse[FamilyMe])
def transfer_owner(
    payload: TransferRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[FamilyMe]:
    membership = require_owner(db, current_user.id)
    if payload.user_id == current_user.id:
        raise ApiError(400, 4001, "你已经是家庭管理员")

    target = db.scalar(
        select(FamilyMember).where(
            FamilyMember.family_id == membership.family_id,
            FamilyMember.user_id == payload.user_id,
        )
    )
    if target is None:
        raise ApiError(404, 2004, "该成员不在家庭中")

    membership.role = "member"
    target.role = "owner"
    db.commit()

    family = db.get(Family, membership.family_id)
    if family is None:
        raise ApiError(400, 1002, "家庭不存在")
    return ApiResponse(data=build_family_me(db, family, current_user.id))


@router.delete("/me/membership", response_model=ApiResponse[dict])
def leave_family(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    membership = require_membership(db, current_user.id)
    if membership.role == "owner":
        raise ApiError(400, 2006, "管理员请先转让管理员或解散家庭")

    db.delete(membership)
    db.commit()
    return ApiResponse(data={})


@router.delete("/me", response_model=ApiResponse[dict])
def dissolve_family(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ApiResponse[dict]:
    membership = require_owner(db, current_user.id)
    family = db.get(Family, membership.family_id)
    if family is None:
        raise ApiError(400, 1002, "家庭不存在")

    db.delete(family)
    db.commit()
    return ApiResponse(data={})
