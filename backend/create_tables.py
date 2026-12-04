"""Create schemas then all tables from SQLAlchemy models."""
import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from app.models import Base
from app.core.config import get_settings

settings = get_settings()

SCHEMAS = [
    "branch", "customer", "fleet", "maintenance", "driver",
    "subrent", "crm", "erp", "forms", "audit", "rag", "system_meta",
]


async def main():
    engine = create_async_engine(settings.database_url)

    # Step 1: Create all schemas
    async with engine.connect() as conn:
        for schema in SCHEMAS:
            await conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
            print(f'Created schema: {schema}')
        await conn.commit()

    # Step 2: Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print('\nAll tables created successfully!')


asyncio.run(main())
