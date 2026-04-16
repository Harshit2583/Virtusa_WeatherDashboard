from __future__ import annotations

from flask import Blueprint, render_template

from app.config import AppConfig


def create_main_blueprint(config: AppConfig) -> Blueprint:
    bp = Blueprint("main", __name__)

    @bp.get("/")
    def home():
        return render_template("home.html", default_city=config.default_city)

    @bp.get("/trends")
    def trends():
        return render_template("trends.html", default_city=config.default_city)

    @bp.get("/prediction")
    def prediction():
        return render_template("prediction.html", default_city=config.default_city)

    return bp

