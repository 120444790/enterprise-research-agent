from typing import Any


class AppException(Exception):

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Any = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details

        super().__init__(message)


class ResourceNotFoundError(AppException):

    def __init__(
        self,
        message: str = "Resource not found",
    ):
        super().__init__(
            message=message,
            code="RESOURCE_NOT_FOUND",
            status_code=404,
        )


class BusinessError(AppException):

    def __init__(
        self,
        message: str,
        code: str = "BUSINESS_ERROR",
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=400,
        )


class PermissionDeniedError(AppException):

    def __init__(
        self,
        message: str = "Permission denied",
    ):
        super().__init__(
            message=message,
            code="PERMISSION_DENIED",
            status_code=403,
        )