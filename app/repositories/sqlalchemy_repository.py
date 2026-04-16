from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.models.weather_record import WeatherRecord
from app.repositories.interfaces import DataRepository


class SqlAlchemyDataRepository(DataRepository):
    def __init__(self, *, engine):
        self._SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

    def _session(self) -> Session:
        return self._SessionLocal()

    def add_weather_record(self, record: WeatherRecord) -> WeatherRecord:
        with self._session() as session:
            session.add(record)
            session.commit()
            session.refresh(record)
            return record

    def get_weather_records(
        self,
        *,
        city: str,
        since: datetime | None = None,
        limit: int | None = None,
        order_asc: bool = True,
    ) -> list[WeatherRecord]:
        stmt = select(WeatherRecord).where(WeatherRecord.city == city)
        if since is not None:
            stmt = stmt.where(WeatherRecord.observed_at >= since)
        stmt = stmt.order_by(WeatherRecord.observed_at.asc() if order_asc else WeatherRecord.observed_at.desc())
        if limit is not None:
            stmt = stmt.limit(limit)

        with self._session() as session:
            return list(session.scalars(stmt).all())

    def get_latest_weather_record(self, *, city: str) -> WeatherRecord | None:
        records = self.get_weather_records(city=city, limit=1, order_asc=False)
        return records[0] if records else None

