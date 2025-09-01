import os
from functools import lru_cache


class BaseConfig:
    CELERY_BROKER_URL: str = os.environ.get("CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = os.environ.get("CELERY_RESULT_BACKEND")
    CELERY_BEAT_SCHEDULE_FILENAME: str = os.environ.get(
        "CELERY_BEAT_SCHEDULE_FILENAME", "/beat_db/celerybeat-schedule"
    )

    # Broker connection settings
    CELERY_BROKER_HEARTBEAT: int = 60
    CELERY_BROKER_HEARTBEAT_CHECKRATE: float = float(
        os.environ.get("CELERY_BROKER_HEARTBEAT_CHECKRATE", 2.0)
    )
    CELERY_BROKER_CONNECTION_MAX_RETRIES: int = 10
    CELERY_BROKER_CONNECTION_RETRY: bool = True
    CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP: bool = True
    CELERY_BROKER_CONNECTION_TIMEOUT: int = 30

    # Task handling settings
    CELERY_VISIBILITY_TIMEOUT: int = 43200
    CELERY_ACKS_LATE: bool = True
    CELERY_TASK_REJECT_ON_WORKER_LOST: bool = True
    CELERY_WORKER_PREFETCH_MULTIPLIER: int = 1
    CELERY_WORKER_MAX_TASKS_PER_CHILD: int = 1000

    # Task execution settings
    CELERY_TASK_ALWAYS_EAGER: bool = False
    CELERY_TASK_EAGER_PROPAGATES: bool = True
    
    CELERY_BEAT_SCHEDULE: dict = {}


@lru_cache()
def get_settings() -> BaseConfig:
    return BaseConfig()


settings = get_settings()