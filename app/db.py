import logging
import os

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

log = logging.getLogger("uvicorn")


def get_database_url():
    """Get database URL with proper scheme for Tortoise ORM"""
    db_url = os.environ.get("DATABASE_URL")
    if db_url and db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "postgres://", 1)
    return db_url


TORTOISE_ORM = {
    "connections": {"default": get_database_url()},
    "apps": {
        "models": {
            "models": [
                "aerich.models",
                "app.models.database",
            ],
            "default_connection": "default",
        },
    },
}


def init_db(app: FastAPI) -> None:
    register_tortoise(app, config=TORTOISE_ORM)