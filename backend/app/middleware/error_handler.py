"""Correlation ID middleware and consistent JSON error handlers."""
from __future__ import annotations

import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response


def _error_payload(
    *,
    error_code: str,
    status_code: int,
    message: str,
    correlation_id: str,
    remediation: str | None = None,
    details: object | None = None,
) -> dict:
    payload = {
        "error": {
            "code": error_code,
            "status": status_code,
            "message": message,
            "correlation_id": correlation_id,
            "remediation": remediation,
        }
    }
    if details is not None:
        payload["error"]["details"] = details
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def handle_app_exception(request: Request, exc: AppException):
        cid = getattr(request.state, "correlation_id", str(uuid.uuid4()))
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(
                error_code=exc.error_code,
                status_code=exc.status_code,
                message=exc.message,
                correlation_id=cid,
                remediation=exc.remediation,
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        cid = getattr(request.state, "correlation_id", str(uuid.uuid4()))
        sanitized = [
            {
                "loc": [str(x) for x in err.get("loc", [])],
                "msg": err.get("msg", "Invalid input"),
                "type": err.get("type", "validation_error"),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_error_payload(
                error_code="REQUEST_VALIDATION_ERROR",
                status_code=422,
                message="Request payload validation failed.",
                correlation_id=cid,
                remediation="Verify the required fields and data types.",
                details=sanitized,
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception):
        cid = getattr(request.state, "correlation_id", str(uuid.uuid4()))
        logger.exception("Unhandled error [correlation_id=%s]: %s", cid, type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content=_error_payload(
                error_code="INTERNAL_SERVER_ERROR",
                status_code=500,
                message="An unexpected server error occurred.",
                correlation_id=cid,
                remediation="Retry the request or contact support with the correlation ID.",
            ),
        )
