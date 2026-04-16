from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def create_db_engine(database_url: str):
    # SQLite needs special connect args for multithreaded Flask dev server.
    if database_url.startswith("sqlite:///"):
        return create_engine(database_url, connect_args={"check_same_thread": False})
    return create_engine(database_url)


def init_db(engine) -> None:
    from app.models.weather_record import WeatherRecord  # noqa: F401

    Base.metadata.create_all(bind=engine)

