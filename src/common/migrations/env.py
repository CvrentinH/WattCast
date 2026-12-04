import logging
from collections.abc import Iterable

from alembic.migration import MigrationContext
from alembic.operations import MigrationScript
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, pool
from sqlalchemy.schema import CreateSchema

from alembic import context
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


def process_revision_directives(
    migration_context: MigrationContext,
    _revision: str | Iterable[str | None],
    directives: list[MigrationScript],
) -> None:
    if not directives:
        return

    config = migration_context.config
    if config is None:
        raise RuntimeError("Alembic config missing")
    cmd_opts = config.cmd_opts
    if cmd_opts is not None and getattr(cmd_opts, "rev_id", None):
        return

    script_directory = ScriptDirectory.from_config(config)
    last_id = max(
        (int(rev.revision) for rev in script_directory.walk_revisions() if rev.revision.isdigit()),
        default=0,
    )
    directives[0].rev_id = f"{last_id + 1:04d}"


def run_migrations_online() -> None:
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
            process_revision_directives=process_revision_directives,
        )

        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
