"""统一模型注册模块。

集中导入所有 ORM 模型，确保 Alembic autogenerate 与
Base.metadata.create_all 能够发现并注册全部表结构。

新增模型时，只需在此追加 import。
"""

from app.models.task import Task

__all__ = ["Task"]