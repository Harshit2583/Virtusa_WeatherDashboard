from __future__ import annotations

from flask import Flask
from dotenv import load_dotenv

from app.config import AppConfig
from app.container import build_container, Container
from app.routes.api_routes import create_api_blueprint
from app.routes.main_routes import create_main_blueprint
from app.models.db import init_db


def create_app(container: Container | None = None) -> Flask:
    load_dotenv()

    config = AppConfig.from_env()
    container = container or build_container(config)

    app = Flask(__name__)
    app.config["APP_CONFIG"] = config
    app.config["CONTAINER"] = container

    init_db(container.db_engine)

    app.register_blueprint(create_main_blueprint(config))
    app.register_blueprint(create_api_blueprint(container, config), url_prefix="/api")

    return app

