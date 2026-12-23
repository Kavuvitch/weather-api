
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import HTTPException

from sqlalchemy.exc import SQLAlchemyError

from exceptions import AppError
from logger import logger


def register_error_handlers(app: FastAPI):

    @app.exception_handler(AppError)
    async def app_error_handler(
        request: Request,
        exc: AppError
    ):
        if exc.status_code >= 500:
            logger.error(
                "%s | %s",
                exc.error_code,
                exc.message,
                exc_info=exc
            )
        else:
            logger.warning(
                "%s | %s",
                exc.error_code,
                exc.message
            )

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.error_code,
                "detail": exc.message,
                **({"locations": exc.locations} if hasattr(exc, "locations") else {})
            }
        )


    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError
    ):
        logger.warning(
            "Validation failed: %s",
            request.url.path
        )

        errors = [
            {
                "location": list(error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            }
            for error in exc.errors()
        ]

        return JSONResponse(
            status_code=422,
            content={
                "error": "VALIDATION_ERROR",
                "detail": "Invalid request data",
                "errors": errors
            }
        )


    @app.exception_handler(HTTPException)
    async def http_error_handler(
        request: Request,
        exc: HTTPException
    ):
        logger.warning(
            "HTTP %s | %s",
            exc.status_code,
            request.url.path
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers=exc.headers,
            content={
                "error": f"HTTP_{exc.status_code}",
                "detail": exc.detail
            }
        )


    @app.exception_handler(SQLAlchemyError)
    async def database_error_handler(
        request: Request,
        exc: SQLAlchemyError
    ):
        logger.error(
            "Database operation failed",
            exc_info=exc
        )

        return JSONResponse(
            status_code=500,
            content={
                "error": "DATABASE_ERROR",
                "detail": "Database operation failed"
            }
        )


    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        exc: Exception
    ):
        logger.error(
            "Unexpected server error",
            exc_info=exc
        )

        return JSONResponse(
            status_code=500,
            content={
                "error": "INTERNAL_ERROR",
                "detail": "Internal server error"
            }
        )
