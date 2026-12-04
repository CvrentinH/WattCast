from pathlib import Path

from alembic.config import Config
from alembic.util.exc import CommandError
from sqlalchemy.exc import SQLAlchemyError

from alembic import command
from common.config import PostgreSettings
from common.exceptions import DBInitError


def run_database_migrations() -> None:
    settings = PostgreSettings()
    migrations_dir = Path(__file__).resolve().parent
    pyproject_toml = Path(__file__).resolve().parents[3] / "pyproject.toml"

    if not (migrations_dir / "env.py").is_file():
        raise DBInitError(f"Alembic environment not found: {migrations_dir / 'env.py'}")

    config = Config(toml_file=pyproject_toml) if pyproject_toml.is_file() else Config()
    config.set_main_option("script_location", str(migrations_dir))
    config.set_main_option("sqlalchemy.url", settings.postgres_url.replace("%", "%%"))

    try:
        command.upgrade(config, "head")
    except (SQLAlchemyError, CommandError) as error:
        raise DBInitError(f"Impossible d'appliquer les migrations PostgreSQL: {error}") from error
