from __future__ import annotations

from datetime import datetime, timedelta, timezone
import csv
import io

from flask import Blueprint, Response, jsonify, request

from app.config import AppConfig
from app.container import Container
from app.models.weather_record import WeatherRecord


def _norm_city(raw: str | None, default_city: str) -> str:
    city = (raw or "").strip()
    return city or default_city


def create_api_blueprint(container: Container, config: AppConfig) -> Blueprint:
    bp = Blueprint("api", __name__)

    @bp.get("/current")
    def current_weather():
        city = _norm_city(request.args.get("city"), config.default_city)
        try:
            dto = container.weather_service.fetch_current_weather(city=city)
            record = WeatherRecord(
                city=dto.city,
                observed_at=dto.observed_at,
                temperature_c=dto.temperature_c,
                humidity_pct=dto.humidity_pct,
                weather_main=dto.weather_main,
            )
            container.repository.add_weather_record(record)
            return jsonify({"ok": True, "data": record.to_dict()})
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 400

    @bp.get("/trends")
    def trends():
        city = _norm_city(request.args.get("city"), config.default_city)
        days = int(request.args.get("days", "7"))
        days = max(1, min(days, 60))
        since = datetime.now(timezone.utc) - timedelta(days=days)

        records = container.repository.get_weather_records(city=city, since=since, order_asc=True)
        return jsonify(
            {
                "ok": True,
                "city": city,
                "data": {
                    "labels": [r.observed_at.isoformat() for r in records],
                    "temperature_c": [r.temperature_c for r in records],
                    "humidity_pct": [r.humidity_pct for r in records],
                },
            }
        )

    @bp.get("/predict")
    def predict():
        city = _norm_city(request.args.get("city"), config.default_city)
        days_ahead = int(request.args.get("days", "5"))
        days_ahead = max(1, min(days_ahead, 14))

        history_days = int(request.args.get("history_days", "30"))
        history_days = max(1, min(history_days, 365))
        since = datetime.now(timezone.utc) - timedelta(days=history_days)

        records = container.repository.get_weather_records(city=city, since=since, order_asc=True)
        history_points = [(r.observed_at, r.temperature_c) for r in records]

        try:
            preds = container.prediction_service.predict_next_days_temperature(
                history_points=history_points, days_ahead=days_ahead
            )
            return jsonify(
                {
                    "ok": True,
                    "city": city,
                    "model": "linear_regression",
                    "history_points": len(history_points),
                    "data": [{"date": p.date.isoformat(), "temperature_c": p.temperature_c} for p in preds],
                }
            )
        except Exception as e:
            return jsonify({"ok": False, "error": str(e), "history_points": len(history_points)}), 400

    @bp.get("/export.csv")
    def export_csv():
        city = _norm_city(request.args.get("city"), config.default_city)
        days = int(request.args.get("days", "30"))
        days = max(1, min(days, 365))
        since = datetime.now(timezone.utc) - timedelta(days=days)

        records = container.repository.get_weather_records(city=city, since=since, order_asc=True)

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id", "city", "observed_at", "temperature_c", "humidity_pct", "weather_main"])
        for r in records:
            writer.writerow([r.id, r.city, r.observed_at.isoformat(), r.temperature_c, r.humidity_pct, r.weather_main])

        out = buf.getvalue()
        return Response(
            out,
            mimetype="text/csv",
            headers={"Content-Disposition": f'attachment; filename="weather_{city}_{days}d.csv"'},
        )

    return bp

