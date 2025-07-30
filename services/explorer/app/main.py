from fastapi import FastAPI
from app.api.health import router as health_router
from app.api.v1.query_execution import router as query_execution_router
from app.api.v1.query_results import router as query_results_router
from shared.utils.logging import setup_logging

# Setup logging for explorer service
setup_logging(level="INFO", service_name="explorer")

app = FastAPI(title="Explorer", version="0.1.0")

# Include routers
app.include_router(health_router)
app.include_router(query_execution_router)
app.include_router(query_results_router)
