from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.weather_record import CurrentWeatherDTO


class WeatherService(ABC):
    @abstractmethod
    def fetch_current_weather(self, *, city: str) -> CurrentWeatherDTO:
        raise NotImplementedError

