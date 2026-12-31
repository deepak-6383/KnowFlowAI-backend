"""Centralized exception handling."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Base for LLM failures. status_code and detail are safe to show clients."""

    status_code = 502
    detail = "The language model returned an invalid response."


class LLMUnavailableError(LLMError):
    status_code = 503
    detail = "The language model is unavailable. Please try again later."


class LLMTimeoutError(LLMError):
    status_code = 504
    detail = "The language model took too long to respond."


async def handle_llm_error(request: Request, exc: LLMError) -> JSONResponse:
    """Log the internal reason and return the matching safe message."""
    logger.warning(
        "event=llm_error type=%s path=%s reason=%s",
        type(exc).__name__,
        request.url.path,
        exc,
    )
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    """Log the full error, but return only a generic message to the client."""
    logger.error(
        "event=unhandled_error method=%s path=%s",
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(LLMError, handle_llm_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
