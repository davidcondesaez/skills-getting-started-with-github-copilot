import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    original = copy.deepcopy(activities)
    yield TestClient(app)
    activities.clear()
    activities.update(original)


def test_get_activities(client):
    response = client.get("/activities")
    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_signup_success(client):
    email = "new@mergington.edu"
    response = client.post("/activities/Chess Club/signup", params={"email": email})
    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]


def test_signup_duplicate(client):
    email = activities["Chess Club"]["participants"][0]
    response = client.post("/activities/Chess Club/signup", params={"email": email})
    assert response.status_code == 400


def test_signup_unknown_activity(client):
    response = client.post("/activities/Nope/signup", params={"email": "a@b.edu"})
    assert response.status_code == 404


def test_unregister_success(client):
    email, other = activities["Chess Club"]["participants"][:2]
    response = client.delete("/activities/Chess Club/participants", params={"email": email})
    assert response.status_code == 200
    assert activities["Chess Club"]["participants"] == [other]


def test_unregister_not_signed_up(client):
    response = client.delete(
        "/activities/Chess Club/participants", params={"email": "ghost@mergington.edu"}
    )
    assert response.status_code == 404


def test_unregister_unknown_activity(client):
    response = client.delete("/activities/Nope/participants", params={"email": "a@b.edu"})
    assert response.status_code == 404
