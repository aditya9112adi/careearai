"""Structured application exceptions with error codes and remediation hints."""
from __future__ import annotations

from typing import Optional


class AppException(Exception):
    def __init__(
        self,
        message: str,
        *,
        status_code: int = 400,
        error_code: str = "BAD_REQUEST",
        remediation: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.remediation = remediation


class NotFoundError(AppException):
    def __init__(self, message: str = "Resource not found", remediation: Optional[str] = None) -> None:
        super().__init__(
            message,
            status_code=404,
            error_code="NOT_FOUND",
            remediation=remediation or "Verify the resource identifier and try again.",
        )


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Authentication required", remediation: Optional[str] = None) -> None:
        super().__init__(
            message,
            status_code=401,
            error_code="UNAUTHORIZED",
            remediation=remediation or "Please sign in with a valid account and retry.",
        )


class ForbiddenError(AppException):
    def __init__(self, message: str = "Access denied", remediation: Optional[str] = None) -> None:
        super().__init__(
            message,
            status_code=403,
            error_code="FORBIDDEN",
            remediation=remediation or "You do not have permission to perform this action.",
        )


class ConflictError(AppException):
    def __init__(self, message: str = "Resource conflict", remediation: Optional[str] = None) -> None:
        super().__init__(
            message,
            status_code=409,
            error_code="CONFLICT",
            remediation=remediation or "Use a unique value or update the existing record.",
        )


class ValidationAppError(AppException):
    def __init__(self, message: str, error_code: str = "VALIDATION_ERROR", remediation: Optional[str] = None) -> None:
        super().__init__(
            message,
            status_code=422,
            error_code=error_code,
            remediation=remediation or "Check the submitted input and try again.",
        )
