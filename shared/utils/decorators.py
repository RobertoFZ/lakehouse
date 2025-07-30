"""
Shared utility decorators for error handling and logging
"""

import logging
import functools
from typing import Callable, Any
from fastapi import HTTPException

logger = logging.getLogger(__name__)


def handle_http_errors(
    error_type: str,
    operation_name: str,
    help_message: str = (
        "Please try again or contact support if the issue persists"
    ),
):
    """
    Decorator to handle common HTTP error patterns.

    Args:
        error_type: Type of error for logging and response
        operation_name: Name of the operation for logging
        help_message: Help message to include in error response

    Returns:
        Decorated function with error handling
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            try:
                return await func(*args, **kwargs)
            except HTTPException:
                # Re-raise HTTP exceptions as-is
                raise
            except Exception as e:
                logger.error(f"Unexpected error during {operation_name}: {e}")
                raise HTTPException(
                    status_code=500,
                    detail={
                        "error": f"{operation_name.title()} failed",
                        "message": (
                            f"Unexpected error during {operation_name}: "
                            f"{str(e)}"
                        ),
                        "type": error_type,
                        "help": help_message,
                    },
                )

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except HTTPException:
                # Re-raise HTTP exceptions as-is
                raise
            except Exception as e:
                logger.error(f"Unexpected error during {operation_name}: {e}")
                raise HTTPException(
                    status_code=500,
                    detail={
                        "error": f"{operation_name.title()} failed",
                        "message": (
                            f"Unexpected error during {operation_name}: "
                            f"{str(e)}"
                        ),
                        "type": error_type,
                        "help": help_message,
                    },
                )

        # Return async wrapper if function is async, sync wrapper otherwise
        if hasattr(func, "__code__") and func.__code__.co_flags & 0x80:
            return async_wrapper
        return sync_wrapper

    return decorator


def handle_sql_validation_errors(func: Callable) -> Callable:
    """
    Decorator to handle SQL validation errors specifically.

    Returns:
        Decorated function with SQL validation error handling
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            # Check if it's a SQL validation error
            if "SqlValidationError" in str(type(e).__name__):
                logger.error(f"SQL validation failed: {e}")
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "SQL validation failed",
                        "message": str(e),
                        "type": "sql_validation_error",
                        "help": "Check your SQL syntax and ensure it's valid",
                    },
                )
            # Re-raise other exceptions
            raise

    return wrapper


def log_operation(operation_name: str):
    """
    Decorator to log operation start and success.

    Args:
        operation_name: Name of the operation to log

    Returns:
        Decorated function with logging
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            logger.info(f"Starting {operation_name}")
            result = await func(*args, **kwargs)
            logger.info(f"Completed {operation_name} successfully")
            return result

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            logger.info(f"Starting {operation_name}")
            result = func(*args, **kwargs)
            logger.info(f"Completed {operation_name} successfully")
            return result

        # Return async wrapper if function is async, sync wrapper otherwise
        if hasattr(func, "__code__") and func.__code__.co_flags & 0x80:
            return async_wrapper
        return sync_wrapper

    return decorator 