from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, comment="微信 openid"
    )
    unionid: Mapped[str | None] = mapped_column(
        String(64), nullable=True, comment="微信 unionid"
    )
    nickname: Mapped[str] = mapped_column(
        String(64), default="", server_default="", comment="昵称"
    )
    avatar_url: Mapped[str] = mapped_column(
        String(512), default="", server_default="", comment="头像地址"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        comment="更新时间",
    )
