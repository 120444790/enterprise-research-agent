from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

router = APIRouter()

@router.get("/live")
async def liveness():
    return {
        "status": "alive"
    }

@router.get("/ready")
async def readiness(request: Request):

    database_status = "ok"
    redis_status = "ok"

    try:
        engine = request.app.state.engine

        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

    except Exception:
        database_status = "unavailable"

    try:
        redis = request.app.state.redis
        await redis.ping()

    except Exception:
        redis_status = "unavailable"

    ready = (
        database_status == "ok"
        and redis_status == "ok"
    )

    response = {
        "status": "ready" if ready else "not_ready",
        "dependencies": {
            "postgresql": database_status,
            "redis": redis_status,
        }
    }

    return JSONResponse(
        status_code=200 if ready else 503,
        content=response,
    )
