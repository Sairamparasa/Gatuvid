from langgraph.checkpoint.postgres import PostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import settings


def setup_checkpoints() -> None:
    with PostgresSaver.from_conn_string(
        settings().database_url.get_secret_value()
    ) as checkpointer:
        checkpointer.setup()



def create_pool() -> ConnectionPool:
    return ConnectionPool(
        conninfo=settings().database_url.get_secret_value(),
        min_size=1,
        max_size=5,
        timeout=5,
        open=False,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
        },
    )

if __name__ == "__main__":
    setup_checkpoints()