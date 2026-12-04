"""model 的 metadata 與升級後的資料庫不能有差異。"""

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import AsyncEngine

import appraisal.models  # noqa: F401  # 匯入後 metadata 才包含全部資料表
from appraisal.db import metadata


def _compare(connection: Connection) -> list[object]:
    context = MigrationContext.configure(
        connection, opts={"compare_type": True, "compare_server_default": True}
    )
    return list(compare_metadata(context, metadata))


async def test_models_and_migrated_database_have_no_differences(engine: AsyncEngine) -> None:
    async with engine.connect() as connection:
        differences = await connection.run_sync(_compare)

    assert differences == [], f"models and migrations should match, found: {differences!r}"
