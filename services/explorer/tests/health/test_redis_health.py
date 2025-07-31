"""
Tests for Redis health endpoint
"""

from pytest_mock import MockerFixture
from expects import expect, have_key, equal


def test_redis_health_endpoint_success(mocker: MockerFixture, client):
    """Test the /health/redis endpoint with successful Redis connection"""
    mock_redis = mocker.patch("app.api.health.check_redis_health")
    mock_redis.return_value = {
        "status": "healthy",
        "details": {"connection": "ok", "service": "explorer"},
    }

    response = client.get("/health/redis")

    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("details"))
    expect(response.json()["status"]).to(equal("healthy"))
    expect(response.json()["details"]["connection"]).to(equal("ok"))
    expect(response.json()["details"]["service"]).to(equal("explorer"))
    mock_redis.assert_called_once()


def test_redis_health_endpoint_failure(mocker: MockerFixture, client):
    """Test the /health/redis endpoint with Redis connection failure"""
    mock_redis = mocker.patch("app.api.health.check_redis_health")
    mock_redis.return_value = {
        "status": "unhealthy",
        "details": {
            "connection": "failed",
            "error": "Redis connection refused",
            "service": "explorer",
        },
    }

    response = client.get("/health/redis")

    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("details"))
    expect(response.json()["status"]).to(equal("unhealthy"))
    expect(response.json()["details"]["connection"]).to(equal("failed"))
    expect(response.json()["details"]["error"]).to(equal("Redis connection refused"))
