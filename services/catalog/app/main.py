"""
Catalog & Permissions service
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.api.health import router as health_router
from app.api.v1.permissions import router as permissions_router
from app.api.v1.catalog import router as catalog_router
from shared.utils.logging import setup_logging

setup_logging(level="INFO", service_name="catalog")

app = FastAPI(title="Catalog & Permissions", version="0.1.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    """
    Custom exception handler for validation errors.

    Provides user-friendly error messages for validation failures.
    """
    error_details = []

    for error in exc.errors():
        field = error["loc"][-1] if error["loc"] else "unknown"
        message = error["msg"]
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
            "help": "Check the 'details' field for specific validation errors",
        },
    )


# Include routers
app.include_router(health_router)
app.include_router(permissions_router)
app.include_router(catalog_router)
