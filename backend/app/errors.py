import logging
import uuid
from collections.abc import Awaitable, Callable
from http import HTTPStatus

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException

from app.rules.config import MAX_FILE_MB

logger = logging.getLogger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"
FILE_TOO_LARGE = (
    f"The file is over the {MAX_FILE_MB} MB limit. Split it into smaller files and "
    "upload each one."
)
HTTP_MESSAGES = {
    404: "There is nothing at this address. Check the link and try again.",
    405: "This address doesn't support that action. Refresh the page and try again.",
    413: FILE_TOO_LARGE,
}
HTTP_CODES = {413: "file_too_large"}
# Postgres uses these when a connection is lost or the server is stopping.
LOST_CONNECTION_CODES = ("08", "57P")


class ErrorBody(BaseModel):
    code: str
    message: str
    request_id: str


class ApiError(Exception):
    """A failure we expect, with a message that is safe to show to users."""

    def __init__(self, status: HTTPStatus, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def database_unavailable() -> ApiError:
    return ApiError(
        HTTPStatus.SERVICE_UNAVAILABLE,
        "database_unavailable",
        "The app can't reach its database. Wait a minute and try again.",
    )


def error_response(
    request: Request, status: int, code: str, message: str
) -> JSONResponse:
    body = ErrorBody(code=code, message=message, request_id=request.state.request_id)
    return JSONResponse(body.model_dump(), status_code=status)


def handle_api_error(request: Request, error: ApiError) -> JSONResponse:
    level = logging.ERROR if error.status >= 500 else logging.WARNING
    # The cause is the technical reason, which users don't see.
    logger.log(
        level,
        "%s %s failed: %s (%s) request_id=%s",
        request.method,
        request.url.path,
        error.code,
        error.__cause__ or error.message,
        request.state.request_id,
    )
    return error_response(request, error.status, error.code, error.message)


def handle_database_error(request: Request, error: OperationalError) -> JSONResponse:
    code = getattr(error.orig, "sqlstate", None)
    if code and not code.startswith(LOST_CONNECTION_CODES):
        # The database answered, so this is our problem and not the connection.
        raise error
    unavailable = database_unavailable()
    unavailable.__cause__ = error
    return handle_api_error(request, unavailable)


def handle_http_error(request: Request, error: HTTPException) -> JSONResponse:
    status = error.status_code
    code = HTTP_CODES.get(status, HTTPStatus(status).name.lower())
    logger.warning(
        "%s %s failed: %s request_id=%s",
        request.method,
        request.url.path,
        code,
        request.state.request_id,
    )
    message = HTTP_MESSAGES.get(
        error.status_code, "The request was refused. Check it and try again."
    )
    return error_response(request, error.status_code, code, message)


def handle_invalid_input(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    problems = "; ".join(
        f"{'.'.join(str(part) for part in item['loc'][1:])}: {item['msg']}"
        for item in error.errors()
    )
    logger.warning(
        "%s %s failed: invalid input (%s) request_id=%s",
        request.method,
        request.url.path,
        problems,
        request.state.request_id,
    )
    return error_response(
        request,
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "invalid_input",
        f"Some of the input is not valid. Fix it and try again. {problems}",
    )


async def handle_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Give each request an ID and catch anything no other handler caught.

    This is middleware, not an `Exception` handler, because Starlette re-raises
    after an `Exception` handler and the server would log the error twice.
    """
    request.state.request_id = uuid.uuid4().hex
    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "%s %s failed unexpectedly request_id=%s",
            request.method,
            request.url.path,
            request.state.request_id,
        )
        response = error_response(
            request,
            HTTPStatus.INTERNAL_SERVER_ERROR,
            "unexpected_error",
            "The app hit a problem it didn't expect. Try again. If it keeps "
            "happening, report it with the request ID.",
        )
    response.headers[REQUEST_ID_HEADER] = request.state.request_id
    return response


def add_error_handling(app: FastAPI) -> None:
    app.middleware("http")(handle_request)
    app.exception_handler(ApiError)(handle_api_error)
    app.exception_handler(OperationalError)(handle_database_error)
    app.exception_handler(HTTPException)(handle_http_error)
    app.exception_handler(RequestValidationError)(handle_invalid_input)
