from collections.abc import Sequence
from typing import cast

from sqlalchemy import CursorResult, Select, delete, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

# --- CRUD Utils ---


async def create[Model: SQLModel](
    instance: Model,
    db_session: AsyncSession,
) -> Model:
    """Insert a new row and flush it; the caller's transaction boundary commits."""
    db_session.add(instance)
    await db_session.flush()
    return instance


async def get_one[Model: SQLModel](
    model: type[Model],
    pk: object,
    db_session: AsyncSession,
) -> Model | None:
    """Fetch a single row by primary key."""
    return await db_session.get(model, pk)


async def get_all[Model: SQLModel](
    stmt: Select,
    db_session: AsyncSession,
) -> Sequence[Model]:
    """Fetch all rows. Pass pre-built query statement from upper layer."""
    result = await db_session.execute(stmt)
    return result.scalars().all()


async def delete_by_id[Model: SQLModel](
    model: type[Model],
    pk: object,
    db_session: AsyncSession,
) -> bool:
    """Delete by primary key. Returns True if a row was actually deleted."""
    pk_col = inspect(model, raiseerr=True).primary_key[0]
    stmt = delete(model).where(pk_col == pk)

    result = cast(CursorResult, await db_session.execute(stmt))
    return result.rowcount > 0


async def check_exists[Model: SQLModel](
    model: type[Model],
    db_session: AsyncSession,
    filters: dict | None = None,
) -> bool:
    """Check if any row exists.  Uses SELECT 1 (portable across all RDBMS)."""
    stmt = select(1).select_from(model).limit(1)
    if filters:
        for key, value in filters.items():
            stmt = stmt.where(getattr(model, key) == value)

    result = await db_session.execute(stmt)
    return result.scalar() is not None


async def get_one_by_query(q: Select, db_session: AsyncSession):
    result = await db_session.execute(q)
    return result.scalar_one_or_none()


async def execute_query(
    query,
    db_session: AsyncSession,
):
    """caller must interpret the result
    one_or_none(), all(), scalar(), etc -> since the shape varies per query and this helper can't assume one
    """

    return await db_session.execute(query)
