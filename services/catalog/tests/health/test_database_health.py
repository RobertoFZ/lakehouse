"""
Tests for database health endpoint
"""

from pytest_mock import MockerFixture
from expects import expect, have_key, equal


def test_database_health_endpoint_success(
    mocker: MockerFixture, client
):
    """Test the /health/database endpoint with successful database connection"""
    mock_db = mocker.patch('app.api.health.check_database_health')
    mock_db.return_value = {
        "status": "healthy",
        "details": {
            "connection": "ok",
            "tables_count": 5,
            "response_time_ms": 0
        }
    }
    
    response = client.get("/health/database")
    
    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("details"))
    expect(response.json()["status"]).to(equal("healthy"))
    expect(response.json()["details"]["connection"]).to(equal("ok"))
    expect(response.json()["details"]["tables_count"]).to(equal(5))
    mock_db.assert_called_once()


def test_database_health_endpoint_failure(
    mocker: MockerFixture, client
):
    """Test the /health/database endpoint with database connection failure"""
    mock_db = mocker.patch('app.api.health.check_database_health')
    mock_db.return_value = {
        "status": "unhealthy",
        "details": {
            "connection": "failed",
            "error": "Connection timeout"
        }
    }
    
    response = client.get("/health/database")
    
    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("details"))
    expect(response.json()["status"]).to(equal("unhealthy"))
    expect(response.json()["details"]["connection"]).to(equal("failed"))
    expect(response.json()["details"]["error"]).to(equal("Connection timeout")) 