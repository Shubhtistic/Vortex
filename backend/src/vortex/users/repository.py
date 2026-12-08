from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import col

from src.vortex.infrastructure.repo_helpers import (
    check_exists,
    create,
    get_all,
    get_one_by_query,
)

from .models import User

MAX_BIND_PARAMETERS = 32_767


class UserRepository:
    @staticmethod
    async def check_by_email(db_session: AsyncSession, email: str) -> bool:
        return await check_exists(
            model=User, db_session=db_session, filters={"email": email}
        )

    @staticmethod
    async def create_user(db_session: AsyncSession, instance: User) -> User:
        return await create(instance=instance, db_session=db_session)

    @staticmethod
    async def get_by_email(db_session: AsyncSession, email: str) -> User | None:
        qry = select(User).where(col(User.email) == email, col(User.is_active) == True)

        return await get_one_by_query(qry, db_session)

    @staticmethod
    async def find_by_email(db_session: AsyncSession, email: str) -> User | None:
        qry = select(User).where(col(User.email) == email)
        return await get_one_by_query(qry, db_session)

    @staticmethod
    async def get_by_ids(db_session: AsyncSession, user_ids: list[UUID]) -> list[User]:
        if not user_ids:
            return []
        users: list[User] = []
        for start in range(0, len(user_ids), MAX_BIND_PARAMETERS):
            q = select(User).where(
                col(User.id).in_(user_ids[start : start + MAX_BIND_PARAMETERS]),
                col(User.is_active) == True,
            )
            users.extend(await get_all(stmt=q, db_session=db_session))
        return users

    @staticmethod
    async def get_user_by_id(user_id: UUID, db_session: AsyncSession) -> User | None:

        qry = select(User).where(col(User.id) == user_id, col(User.is_active) == True)

        return await get_one_by_query(qry, db_session)
