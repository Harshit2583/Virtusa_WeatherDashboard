from __future__ import annotations

from datetime import datetime, timezone
import requests

from app.config import AppConfig
from app.models.weather_record import CurrentWeatherDTO
from app.services.interfaces import WeatherService


class OpenWeatherMapWeatherService(WeatherService):
    def __init__(self, config: AppConfig):
        self._config = config

    def fetch_current_weather(self, *, city: str) -> CurrentWeatherDTO:
        if not self._config.openweather_api_key:
            raise ValueError("Missing OPENWEATHER_API_KEY. Set it in .env or environment variables.")

        resp = requests.get(
            self._config.openweather_base_url,
            params={"q": city, "appid": self._config.openweather_api_key, "units": self._config.units},
            timeout=15,
        )
        if resp.status_code != 200:
            try:
                payload = resp.json()
                msg = payload.get("message") or "OpenWeatherMap error"
            except Exception:
                msg = resp.text or "OpenWeatherMap error"
            raise ValueError(f"OpenWeatherMap API error ({resp.status_code}): {msg}")

        payload = resp.json()
        observed_at = datetime.fromtimestamp(int(payload["dt"]), tz=timezone.utc)
        temp_c = float(payload["main"]["temp"])
        humidity = float(payload["main"]["humidity"])
        weather_main = ""
        if isinstance(payload.get("weather"), list) and payload["weather"]:
            weather_main = str(payload["weather"][0].get("main") or "")

        return CurrentWeatherDTO(
            city=str(payload.get("name") or city),
            observed_at=observed_at,
            temperature_c=temp_c,
            humidity_pct=humidity,
            weather_main=weather_main,
        )

