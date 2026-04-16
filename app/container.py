from __future__ import annotations

from dataclasses import dataclass

from app.config import AppConfig
from app.models.db import create_db_engine
from app.repositories.interfaces import DataRepository
from app.repositories.sqlalchemy_repository import SqlAlchemyDataRepository
from app.services.interfaces import WeatherService
from app.services.openweather_service import OpenWeatherMapWeatherService
from app.services.prediction_interfaces import PredictionService
from app.services.linear_regression_prediction import LinearRegressionPredictionService


@dataclass(frozen=True)
class Container:
    db_engine: object
    repository: DataRepository
    weather_service: WeatherService
    prediction_service: PredictionService


def build_container(config: AppConfig) -> Container:
    engine = create_db_engine(config.database_url)
    repo = SqlAlchemyDataRepository(engine=engine)
    weather = OpenWeatherMapWeatherService(config)
    predictor = LinearRegressionPredictionService()

    return Container(db_engine=engine, repository=repo, weather_service=weather, prediction_service=predictor)

