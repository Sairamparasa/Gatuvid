from alembic import context

from app.db.models import Base
from app.db.session import create_db_engine

def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name == "app_data"
    return True


def run_migrations():
    engine = create_db_engine()

    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=Base.metadata,
                include_schemas=True,
                include_name=include_name,
                version_table_schema="app_data",
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


run_migrations()