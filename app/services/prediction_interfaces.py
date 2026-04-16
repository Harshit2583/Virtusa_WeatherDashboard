from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PredictedPoint:
    date: datetime
    temperature_c: float


class PredictionService(ABC):
    @abstractmethod
    def predict_next_days_temperature(
        self,
        *,
        history_points: list[tuple[datetime, float]],
        days_ahead: int,
    ) -> list[PredictedPoint]:
        raise NotImplementedError

