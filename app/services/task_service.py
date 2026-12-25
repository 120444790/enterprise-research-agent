import hashlib
import json
import uuid

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskStatus

class TaskNotFoundError(Exception):
    pass

class IdempotencyConflictError(Exception):
    pass

class TaskStateConflictError(Exception):
    pass

def calculate_request_hash(data: TaskCreate) -> str:

    canonical_data = json.dumps(
        data.model_dump(mode="json"),
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        canonical_data.encode("utf-8")
    ).hexdigest()

class TaskService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TaskRepository(session)

    async def create_task(
        self,
        *,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
        idempotency_key: str,
        data: TaskCreate,
    ):

        request_hash = calculate_request_hash(data)

        task_data = data.model_dump()

        async with self.session.begin():

            task, created = await self.repository.create_idempotent(
                tenant_id=tenant_id,
                user_id=user_id,
                idempotency_key=idempotency_key,
                request_hash=request_hash,
                task_data=task_data,
            )

            if task.request_hash != request_hash:
                raise IdempotencyConflictError(
                    "Idempotency-Key was already used with a different request"
                )

            return task, created

    async def get_task(
        self,
        *,
        task_id: uuid.UUID,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
    ):

        task = await self.repository.get_by_id(
            task_id=task_id,
            tenant_id=tenant_id,
            user_id=user_id,
        )

        if task is None:
            raise TaskNotFoundError("Task not found")

        return task

    async def cancel_task(
        self,
        *,
        task_id: uuid.UUID,
        tenant_id: uuid.UUID,
        user_id: uuid.UUID,
    ):

        async with self.session.begin():

            task = await self.repository.get_for_update(
                task_id=task_id,
                tenant_id=tenant_id,
                user_id=user_id,
            )

            if task is None:
                raise TaskNotFoundError("Task not found")

            if task.status == TaskStatus.QUEUED:
                task.status = TaskStatus.CANCELLED
                task.completed_at = datetime.now(timezone.utc)

            elif task.status == TaskStatus.RUNNING:
                task.cancel_requested_at = datetime.now(timezone.utc)

            else:
                raise TaskStateConflictError(
                    f"Cannot cancel task in status: {task.status}"
                )

            await self.session.flush()

            return task
