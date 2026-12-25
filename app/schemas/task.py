from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(
        min_length=2,
        max_length=200,
        description="研究任务标题",
    )

    research_query: str = Field(
        min_length=10,
        max_length=10000,
        description="需要研究的问题",
    )

    language: Literal["zh-CN", "en-US"] = "zh-CN"

    output_format: Literal[
        "markdown",
        "html",
        "json",
    ] = "markdown"

    @field_validator("title", "research_query")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("内容不能为空")
        return value.strip()

class TaskAccepted(BaseModel):
    task_id: str
    status: TaskStatus
    message: str

class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    task_id: str = Field(validation_alias="id")
    title: str
    research_query: str
    status: TaskStatus
    language: str
    output_format: str
    error_code: str | None = None
    error_message: str | None = None
    created_at: object
    updated_at: object
    started_at: object | None = None
    completed_at: object | None = None

    @field_validator("task_id", mode="before")
    @classmethod
    def coerce_task_id(cls, value: object) -> str:
        return str(value)