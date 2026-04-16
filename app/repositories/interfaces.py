from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from app.models.weather_record import WeatherRecord


class DataRepository(ABC):
    @abstractmethod
    def add_weather_record(self, record: WeatherRecord) -> WeatherRecord:
        raise NotImplementedError

    @abstractmethod
    def get_weather_records(
        self,
        *,
        city: str,
        since: datetime | None = None,
        limit: int | None = None,
        order_asc: bool = True,
    ) -> list[WeatherRecord]:
        raise NotImplementedError

    @abstractmethod
    def get_latest_weather_record(self, *, city: str) -> WeatherRecord | None:
        raise NotImplementedError

