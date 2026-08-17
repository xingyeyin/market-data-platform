from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置，支持 .env 与环境变量覆盖。"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    market_db_url: str = "mysql+pymysql://root:Admin,123@localhost:3306/market_data?charset=utf8mb4"
    market_scheduler: str = "on"
    steam_collect_interval: int = 3600
    fund_collect_interval: int = 43200
    collect_timeout: int = 15

    @property
    def scheduler_enabled(self) -> bool:
        return self.market_scheduler.strip().lower() in ("on", "1", "true", "yes")


@lru_cache
def get_settings() -> Settings:
    return Settings()
