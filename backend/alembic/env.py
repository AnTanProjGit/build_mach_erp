import sys
from sqlalchemy import pool, create_engine

from alembic import context
from app.models import Base

config = context.config

target_metadata = Base.metadata


def include_name(name, type_, parent_names):
    if type_ == "schema":
        return name in {
            "branch", "customer", "fleet", "maintenance", "driver", "subrent",
            "crm", "erp", "forms", "audit", "rag", "meta",
        }
    return True


def run_migrations() -> None:
    """Run migrations using sync engine with psycopg2."""
    url = config.get_main_option("sqlalchemy.url")
    if not url:
        print("ERROR: sqlalchemy.url not set in alembic.ini", file=sys.stderr)
        sys.exit(1)

    # Replace asyncpg driver with psycopg2 for sync migrations
    sync_url = url.replace("postgresql+asyncpg://", "postgresql://")

    engine = create_engine(sync_url, poolclass=pool.NullPool)

    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
            include_name=include_name,
        )

        with context.begin_transaction():
            context.run_migrations()

    engine.dispose()
    print("Migrations completed successfully.")


if context.is_offline_mode():
    print("Offline mode not supported", file=sys.stderr)
    sys.exit(1)
else:
    run_migrations()
