"""
Tests for comprehensive health endpoint
"""

import time
from pytest_mock import MockerFixture
from expects import expect, have_key, equal


def test_comprehensive_health_endpoint_all_healthy(mocker: MockerFixture, client):
    """Test the /health endpoint with all services healthy"""
    mock_db = mocker.patch("app.api.health.check_database_health")
    mock_redis = mocker.patch("app.api.health.check_redis_health")
    mock_comprehensive = mocker.patch("app.api.health.get_comprehensive_health_status")
    mock_db.return_value = {"status": "healthy", "details": {"connection": "ok"}}
    mock_redis.return_value = {"status": "healthy", "details": {"connection": "ok"}}
    mock_comprehensive.return_value = {
        "status": "healthy",
        "timestamp": time.time(),
        "response_time_ms": 10.5,
        "services": {
            "server": {"status": "healthy"},
            "database": {"status": "healthy"},
            "redis": {"status": "healthy"},
        },
    }

    response = client.get("/health")

    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("timestamp"))
    expect(response.json()).to(have_key("response_time_ms"))
    expect(response.json()).to(have_key("services"))
    expect(response.json()["status"]).to(equal("healthy"))
    expect(response.json()["services"]).to(have_key("server"))
    expect(response.json()["services"]).to(have_key("database"))
    expect(response.json()["services"]).to(have_key("redis"))
    mock_db.assert_called_once()
    mock_redis.assert_called_once()
    mock_comprehensive.assert_called_once()


def test_comprehensive_health_endpoint_degraded(mocker: MockerFixture, client):
    """Test the /health endpoint with degraded service status"""
    mock_db = mocker.patch("app.api.health.check_database_health")
    mock_redis = mocker.patch("app.api.health.check_redis_health")
    mock_comprehensive = mocker.patch("app.api.health.get_comprehensive_health_status")
    mock_db.return_value = {"status": "healthy", "details": {"connection": "ok"}}
    mock_redis.return_value = {
        "status": "unhealthy",
        "details": {"connection": "failed"},
    }
    mock_comprehensive.return_value = {
        "status": "degraded",
        "timestamp": time.time(),
        "response_time_ms": 15.2,
        "services": {
            "server": {"status": "healthy"},
            "database": {"status": "healthy"},
            "redis": {"status": "unhealthy"},
        },
    }

    response = client.get("/health")

    expect(response.status_code).to(equal(200))
    expect(response.json()["status"]).to(equal("degraded"))
    expect(response.json()["services"]["redis"]["status"]).to(equal("unhealthy"))


def test_comprehensive_health_endpoint_all_unhealthy(mocker: MockerFixture, client):
    """Test the /health endpoint with all services unhealthy"""
    mock_db = mocker.patch("app.api.health.check_database_health")
    mock_redis = mocker.patch("app.api.health.check_redis_health")
    mock_comprehensive = mocker.patch("app.api.health.get_comprehensive_health_status")
    mock_db.return_value = {"status": "unhealthy", "details": {"connection": "failed"}}
    mock_redis.return_value = {
        "status": "unhealthy",
        "details": {"connection": "failed"},
    }
    mock_comprehensive.return_value = {
        "status": "degraded",
        "timestamp": time.time(),
        "response_time_ms": 25.0,
        "services": {
            "server": {"status": "healthy"},
            "database": {"status": "unhealthy"},
            "redis": {"status": "unhealthy"},
        },
    }

    response = client.get("/health")

    expect(response.status_code).to(equal(200))
    expect(response.json()["status"]).to(equal("degraded"))
    expect(response.json()["services"]["database"]["status"]).to(equal("unhealthy"))
    expect(response.json()["services"]["redis"]["status"]).to(equal("unhealthy"))
