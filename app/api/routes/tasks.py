import uuid

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import (
    get_db,
    get_current_principal,
    Principal,
)
from app.schemas.task import (
    TaskCreate,
    TaskAccepted,
    TaskResponse,
)
from app.services.task_service import (
    TaskService,
    TaskNotFoundError,
    IdempotencyConflictError,
    TaskStateConflictError,
)

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post(
    "",
    response_model=TaskAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_task(
    data: TaskCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    principal: Annotated[
        Principal,
        Depends(get_current_principal),
    ],
    idempotency_key: Annotated[
        str,
        Header(
            alias="Idempotency-Key",
            min_length=8,
            max_length=128,
        ),
    ],
):

    service = TaskService(db)

    try:
        task, created = await service.create_task(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            idempotency_key=idempotency_key,
            data=data,
        )

    except IdempotencyConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    return TaskAccepted(
        task_id=str(task.id),
        status=task.status,
        message=(
            "Research task accepted"
            if created
            else "Existing research task returned"
        ),
    )

@router.get(
    "/{task_id}",
    response_model=TaskResponse,
)
async def get_task(
    task_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    principal: Annotated[
        Principal,
        Depends(get_current_principal),
    ],
):

    service = TaskService(db)

    try:
        task = await service.get_task(
            task_id=task_id,
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
        )

    except TaskNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        ) from exc

    return TaskResponse.model_validate(task)

@router.post(
    "/{task_id}/cancel",
    response_model=TaskResponse,
)
async def cancel_task(
    task_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    principal: Annotated[
        Principal,
        Depends(get_current_principal),
    ],
):

    service = TaskService(db)

    try:
        task = await service.cancel_task(
            task_id=task_id,
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
        )

    except TaskNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Task not found",
        ) from exc

    except TaskStateConflictError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    return TaskResponse.model_validate(task)
