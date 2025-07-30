"""
Shared logging configuration
"""

import logging
import sys
from typing import Optional


def setup_logging(
    level: str = "INFO",
    format_string: Optional[str] = None,
    service_name: Optional[str] = None,
) -> None:
    """
    Setup standardized logging configuration.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom log format string
        service_name: Name of the service for logging context
    """
    if format_string is None:
        format_string = (
            "%(asctime)s - %(name)s - %(levelname)s - "
            "%(funcName)s:%(lineno)d - %(message)s"
        )

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # Set specific loggers to avoid duplicate messages
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.WARNING)

    if service_name:
        logger = logging.getLogger(service_name)
        logger.info(f"Logging initialized for {service_name}")


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the given name.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


def log_function_call(logger: logging.Logger, func_name: str, **kwargs):
    """
    Log function call with parameters.

    Args:
        logger: Logger instance
        func_name: Name of the function being called
        **kwargs: Function parameters to log
    """
    # Filter out sensitive parameters
    sensitive_keys = {"password", "token", "secret", "key"}
    safe_params = {
        k: v for k, v in kwargs.items() 
        if k.lower() not in sensitive_keys
    }

    logger.info(f"Calling {func_name} with params: {safe_params}")


def log_function_result(logger: logging.Logger, func_name: str, result=None):
    """
    Log function result.

    Args:
        logger: Logger instance
        func_name: Name of the function
        result: Function result to log
    """
    if result is not None:
        logger.info(f"{func_name} completed successfully")
    else:
        logger.info(f"{func_name} completed")
