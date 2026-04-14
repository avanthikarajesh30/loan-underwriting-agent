"""Tests for loan application API endpoints."""
from __future__ import annotations


def test_create_application(client, sample_application):
    response = client.post("/api/applications/", json=sample_application)
    assert response.status_code == 201
    data = response.json()
    assert data["applicant_name"] == "Test Applicant"
    assert data["credit_score"] == 720
    assert data["status"] == "pending"
    assert "id" in data


def test_list_applications(client, sample_application):
    # Create two applications
    client.post("/api/applications/", json=sample_application)
    client.post("/api/applications/", json={**sample_application, "applicant_name": "Second"})

    response = client.get("/api/applications/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_application(client, sample_application):
    create_resp = client.post("/api/applications/", json=sample_application)
    app_id = create_resp.json()["id"]

    response = client.get(f"/api/applications/{app_id}")
    assert response.status_code == 200
    assert response.json()["id"] == app_id


def test_get_application_not_found(client):
    response = client.get("/api/applications/nonexistent-id")
    assert response.status_code == 404


def test_create_application_invalid_credit_score(client, sample_application):
    invalid = {**sample_application, "credit_score": 200}  # Below 300 minimum
    response = client.post("/api/applications/", json=invalid)
    assert response.status_code == 422


def test_create_application_invalid_ssn(client, sample_application):
    invalid = {**sample_application, "ssn_last4": "abc"}
    response = client.post("/api/applications/", json=invalid)
    assert response.status_code == 422
