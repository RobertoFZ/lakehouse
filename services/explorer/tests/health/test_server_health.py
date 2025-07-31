"""
Tests for server health endpoint
"""

from expects import expect, be_a, have_key, equal


def test_server_health_endpoint(client):
    """Test the /health/server endpoint"""
    response = client.get("/health/server")

    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("status"))
    expect(response.json()).to(have_key("service"))
    expect(response.json()).to(have_key("timestamp"))
    expect(response.json()["status"]).to(equal("healthy"))
    expect(response.json()["service"]).to(equal("explorer"))
    expect(response.json()["timestamp"]).to(be_a(float))
