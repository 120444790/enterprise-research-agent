from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.core.logging import get_logger

logger = get_logger(__name__)


async def app_exception_handler(
    request: Request,
    exc: AppException,
):

    logger.warning(
        "application_exception",
        error_code=exc.code,
        message=exc.message,
        path=request.url.path,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": exc.code,
            "message": exc.message,
            "data": exc.details,
        },
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
):

    logger.exception(
        "unexpected_exception",
        path=request.url.path,
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "code": "INTERNAL_ERROR",
            "message": "Internal server error",
            "data": None,
        },
    )