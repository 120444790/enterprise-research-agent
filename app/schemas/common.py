from typing import Any

from pydantic import BaseModel


class APIResponse(BaseModel):

    success: bool

    code: str

    message: str

    data: Any = None

    request_id: str | None = None