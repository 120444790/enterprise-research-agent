import uuid

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task

class TaskRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_idempotent(
        self,
        *,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
        idempotency_key: str,
        request_hash: str,
        task_data: dict,
    ) -> tuple[Task, bool]:

        task_id = uuid.uuid4()

        statement = (
            insert(Task)
            .values(
                id=task_id,
                tenant_id=tenant_id,
                user_id=user_id,
                idempotency_key=idempotency_key,
                request_hash=request_hash,
                status="queued",
                **task_data,
            )
            .on_conflict_do_nothing(
                constraint="uq_task_tenant_user_idempotency"
            )
            .returning(Task.id)
        )

        result = await self.session.execute(statement)

        inserted_id = result.scalar_one_or_none()

        if inserted_id is not None:
            task = await self.get_by_id(
                task_id=inserted_id,
                tenant_id=tenant_id,
                user_id=user_id,
            )

            return task, True

        # 幂等键已经存在，查询之前的任务
        existing = await self.session.scalar(
            select(Task).where(
                Task.tenant_id == tenant_id,
                Task.user_id == user_id,
                Task.idempotency_key == idempotency_key,
            )
        )

        if existing is None:
            raise RuntimeError(
                "Idempotency conflict occurred but task was not found"
            )

        return existing, False

    async def get_by_id(
        self,
        *,
        task_id: uuid.UUID,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Task | None:

        statement = select(Task).where(
            Task.id == task_id,
            Task.tenant_id == tenant_id,
            Task.user_id == user_id,
        )

        return await self.session.scalar(statement)

    async def get_for_update(
        self,
        *,
        task_id: uuid.UUID,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Task | None:

        statement = (
            select(Task)
            .where(
                Task.id == task_id,
                Task.tenant_id == tenant_id,
                Task.user_id == user_id,
            )
            .with_for_update()
        )

        return await self.session.scalar(statement)

    async def flush(self) -> None:
        await self.session.flush()
