from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "myapp-api"
    # 生产环境必须保持 False；本地开发在 .env 中显式设置 DEBUG=true
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8008
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # 数据库：优先使用 DATABASE_URL，未配置时由 DB_* 拼装
    database_url: str | None = None
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "myapp"
    db_user: str = "myapp"
    db_password: str = ""
    db_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_timeout: int = 30
    db_pool_recycle: int = 3600

    # 微信小程序登录
    wx_appid: str = ""
    wx_secret: str = ""

    # 登录 token
    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_minutes: int = 60 * 24 * 7

    # 业务规则
    undo_seconds: int = 60
    max_habits: int = 5
    invite_expire_hours: int = 24

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        if not self.db_password:
            raise ValueError("请配置 DATABASE_URL，或补充 DB_PASSWORD 等数据库参数")
        user = quote_plus(self.db_user)
        password = quote_plus(self.db_password)
        return (
            f"mysql+pymysql://{user}:{password}@{self.db_host}:{self.db_port}"
            f"/{self.db_name}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
