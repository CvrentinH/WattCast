import logging

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.schema import CreateSchema

from common.config import PostgreSettings
from common.const import PG_SCHEMA_BRONZE
from processing.batch.models import Base

target_metadata = Base.metadata
SCHEMAS = {PG_SCHEMA_BRONZE}

if not logging.getLogger().handlers:
    logging.basicConfig(level=logging.INFO, format="%(levelname)-5.5s [%(name)s] %(message)s")


def include_name(
    name: str | None,
    type_: str,
    _parent_names: object,
    /,
) -> bool:
    if type_ == "schema":
        return name in SCHEMAS
    return True


def run_migrations_online() -> None:
    """Run Alembic migrations against a live PostgreSQL connection."""
    url = context.config.get_alembic_option("sqlalchemy.url")
    if not isinstance(url, str):
        url = PostgreSettings().postgres_url
    connectable = create_engine(url, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        for schema in sorted(SCHEMAS):
            connection.execute(CreateSchema(schema, if_not_exists=True))
        connection.commit()

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
            include_name=include_name,
        )

        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
