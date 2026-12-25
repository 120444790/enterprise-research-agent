from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

class BaseRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(
        self,
        model: Any,
        record_id: Any,
    ):
        statement = select(model).where(
            model.id == record_id
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def flush(self) -> None:
        await self.session.flush()

    async def refresh(self, instance: Any) -> None:
        await self.session.refresh(instance)
