from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url

from ..config import settings


def create_db_engine() -> Engine:
    url = make_url(
        settings().database_url.get_secret_value()
    ).set(drivername="postgresql+psycopg")

    return create_engine(
        url,
        pool_size=3,
        max_overflow=2,
        pool_timeout=5,
        pool_pre_ping=True,
    )