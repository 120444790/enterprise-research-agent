import uuid
from collections.abc import AsyncGenerator
from dataclasses import dataclass

from fastapi import Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

async def get_db(
    request: Request,
) -> AsyncGenerator[AsyncSession, None]:
    session_factory = request.app.state.session_factory

    async with session_factory() as session:
        yield session

def get_redis(request: Request) -> Redis:
    return request.app.state.redis

@dataclass(frozen=True)
class Principal:
    user_id: uuid.UUID
    tenant_id: uuid.UUID

async def get_current_principal() -> Principal:
    """
    仅供本地教学使用。

    生产环境必须替换为 JWT/RBAC 身份解析，
    不允许使用固定身份。
    """

    return Principal(
        user_id=uuid.UUID(
            "11111111-1111-1111-1111-111111111111"
        ),
        tenant_id=uuid.UUID(
            "22222222-2222-2222-2222-222222222222"
        ),
    )