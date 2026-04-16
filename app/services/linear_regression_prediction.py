from __future__ import annotations

from datetime import datetime, timedelta, timezone
import numpy as np

from app.services.prediction_interfaces import PredictedPoint, PredictionService


class LinearRegressionPredictionService(PredictionService):
    """
    Simple univariate linear regression on time -> temperature.
    Uses numpy least squares to avoid heavy ML dependencies.
    """

    def predict_next_days_temperature(
        self,
        *,
        history_points: list[tuple[datetime, float]],
        days_ahead: int,
    ) -> list[PredictedPoint]:
        if days_ahead <= 0:
            return []
        if len(history_points) < 2:
            raise ValueError("Not enough historical points to predict. Fetch/store more data first.")

        points = sorted(history_points, key=lambda p: p[0])
        times = [p[0].astimezone(timezone.utc) for p in points]
        temps = np.array([float(p[1]) for p in points], dtype=float)

        t0 = times[0]
        x = np.array([(t - t0).total_seconds() / 86400.0 for t in times], dtype=float)  # days since first point
        A = np.vstack([x, np.ones(len(x))]).T
        slope, intercept = np.linalg.lstsq(A, temps, rcond=None)[0]

        last_time = times[-1]
        start_x = (last_time - t0).total_seconds() / 86400.0

        preds: list[PredictedPoint] = []
        for i in range(1, days_ahead + 1):
            xi = start_x + i
            yi = float(slope * xi + intercept)
            preds.append(PredictedPoint(date=last_time + timedelta(days=i), temperature_c=yi))

        return preds

