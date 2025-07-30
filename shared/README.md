# Shared Utilities

This package contains shared utilities that can be used across multiple services in the lakehouse monorepo.

## Installation

To install the shared package in development mode, run from the root directory:

```bash
pip install -e shared/
```

## Available Utilities

### Decorators

The `shared.utils.decorators` module provides reusable decorators for common patterns:

#### `@handle_http_errors`
Handles common HTTP error patterns with consistent error responses.

```python
from shared.utils.decorators import handle_http_errors

@handle_http_errors("database_error", "database operation")
def my_function():
    # Your business logic here
    pass
```

#### `@log_operation`
Automatically logs operation start and success.

```python
from shared.utils.decorators import log_operation

@log_operation("my operation")
def my_function():
    # Your business logic here
    pass
```

#### `@handle_sql_validation_errors`
Specifically handles SQL validation errors.

```python
from shared.utils.decorators import handle_sql_validation_errors

@handle_sql_validation_errors
def validate_sql(sql: str):
    # Your SQL validation logic here
    pass
```

## Usage in Services

Import the decorators in your service:

```python
from shared.utils.decorators import handle_http_errors, log_operation

@handle_http_errors("my_error_type", "my operation")
@log_operation("my operation")
def my_service_function():
    # Clean business logic without repetitive error handling
    pass
```

## Benefits

- **DRY Principle**: No more repetitive try-catch blocks
- **Consistency**: Uniform error handling across all services
- **Maintainability**: Error handling logic in one place
- **Reusability**: Same decorators work in any service 