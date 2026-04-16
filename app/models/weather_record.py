from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.db import Base


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    city: Mapped[str] = mapped_column(String(120), index=True)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    temperature_c: Mapped[float] = mapped_column(Float)
    humidity_pct: Mapped[float] = mapped_column(Float)
    weather_main: Mapped[str] = mapped_column(String(80), default="")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "city": self.city,
            "observed_at": self.observed_at.isoformat(),
            "temperature_c": self.temperature_c,
            "humidity_pct": self.humidity_pct,
            "weather_main": self.weather_main,
        }


@dataclass(frozen=True)
class CurrentWeatherDTO:
    city: str
    observed_at: datetime
    temperature_c: float
    humidity_pct: float
    weather_main: str

    @staticmethod
    def now_utc(
        *,
        city: str,
        temperature_c: float,
        humidity_pct: float,
        weather_main: str,
    ) -> "CurrentWeatherDTO":
        return CurrentWeatherDTO(
            city=city,
            observed_at=datetime.now(timezone.utc),
            temperature_c=temperature_c,
            humidity_pct=humidity_pct,
            weather_main=weather_main,
        )

