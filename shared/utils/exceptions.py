"""
Shared exception handling utilities
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def create_validation_exception_handler():
    """
    Create a standardized validation exception handler.

    Returns:
        Exception handler function for RequestValidationError
    """

    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """
        Custom exception handler for validation errors.
        Provides user-friendly error messages for validation failures.
        """
        error_details = []

        for error in exc.errors():
            field = error["loc"][-1] if error["loc"] else "unknown"
            message = error["msg"]

            # Customize messages for common fields
            if field == "page_size":
                if "less than or equal to" in message:
                    message = (
                        f"page_size must be between 1 and 1000, "
                        f"got {error.get('input', 'invalid value')}"
                    )
                elif "greater than or equal to" in message:
                    message = (
                        f"page_size must be at least 1, "
                        f"got {error.get('input', 'invalid value')}"
                    )
            elif field == "page":
                if "greater than or equal to" in message:
                    message = (
                        f"page must be at least 1, "
                        f"got {error.get('input', 'invalid value')}"
                    )

            error_details.append(
                {
                    "field": field,
                    "message": message,
                    "value": error.get("input"),
                    "type": error["type"],
                }
            )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "Validation failed",
                "message": "One or more parameters are invalid",
                "details": error_details,
                "help": ("Check the 'details' field for specific validation errors"),
            },
        )

    return validation_exception_handler


def setup_exception_handlers(app: FastAPI):
    """
    Setup common exception handlers for a FastAPI application.

    Args:
        app: FastAPI application instance
    """
    # Add validation error handler
    validation_handler = create_validation_exception_handler()
    app.add_exception_handler(RequestValidationError, validation_handler)
