from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.exception_handlers import (
    app_exception_handler,
    unexpected_exception_handler,
)
from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.core.logging import setup_logging

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):

    setup_logging(settings.LOG_LEVEL)

    yield

    # 后续在这里统一关闭：
    # PostgreSQL Engine
    # Redis Client
    # OpenAI Client
    # 其他应用级资源


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    debug=settings.DEBUG,
    lifespan=lifespan,
)


app.add_exception_handler(
    AppException,
    app_exception_handler,
)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler,
)


app.include_router(
    api_router,
    prefix=settings.API_PREFIX,
)


@app.get("/")
async def root():

    return {
        "service": settings.APP_NAME,
        "version": "0.1.0",
        "status": "running",
    }