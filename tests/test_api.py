"""Basic API tests."""

import pytest
from fastapi.testclient import TestClient

from middling.main import app

client = TestClient(app)


def test_health():
    """Health endpoint returns ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_scenarios():
    """Scenarios endpoint returns available scenarios."""
    response = client.get("/agents/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert "scenarios" in data
    assert "crisis" in data["scenarios"]
    assert "planning" in data["scenarios"]


def test_run_scenario_requires_input():
    """Run endpoint requires scenario or custom text."""
    response = client.post("/agents/run", json={})
    assert response.status_code == 400
    assert "Provide either" in response.json()["detail"]


def test_run_scenario_invalid():
    """Run endpoint rejects unknown scenarios."""
    response = client.post("/agents/run", json={"scenario": "nonexistent"})
    assert response.status_code == 400
    assert "Unknown scenario" in response.json()["detail"]
