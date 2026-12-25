from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging, get_logger
from app.infrastructure.database import create_database
from app.infrastructure.redis import create_redis

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):

    setup_logging()

    logger = get_logger(__name__)

    database = None
    redis = None

    try:
        logger.info("application_starting")

        # 1. 创建数据库资源
        database = create_database(settings)

        # 2. 创建 Redis 客户端
        redis = create_redis(settings)

        # 3. 数据库启动探测
        async with database.engine.connect() as connection:
            from sqlalchemy import text

            await connection.execute(text("SELECT 1"))

        # 4. Redis 启动探测
        await redis.ping()

        # 5. 注入 app.state
        app.state.engine = database.engine
        app.state.session_factory = database.session_factory
        app.state.redis = redis

        logger.info("application_started")

        yield

    except Exception:
        logger.exception("application_startup_or_runtime_failed")
        raise

    finally:
        logger.info("application_shutting_down")

        # 先关闭 Redis
        if redis is not None:
            await redis.aclose()

        # 再释放数据库连接池
        if database is not None:
            await database.dispose()

        logger.info("application_shutdown_completed")

def create_app() -> FastAPI:

    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    app.include_router(
        api_router,
        prefix=settings.API_PREFIX,
    )

    return app

app = create_app()
