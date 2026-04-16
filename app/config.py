from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    openweather_api_key: str
    database_url: str
    default_city: str = "London"
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5/weather"
    units: str = "metric"

    @staticmethod
    def from_env() -> "AppConfig":
        api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
        db_url = os.getenv("DATABASE_URL", "sqlite:///weather.db").strip()
        default_city = os.getenv("DEFAULT_CITY", "London").strip() or "London"
        return AppConfig(openweather_api_key=api_key, database_url=db_url, default_city=default_city)

