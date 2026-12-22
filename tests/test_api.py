from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def activity_data():
    data = {
        "Art Club": {
            "description": "Make art",
            "schedule": "Fridays",
            "max_participants": 10,
            "participants": ["student@example.com"],
        }
    }
    with patch.dict(activities, data, clear=True):
        yield data


@pytest.fixture
def client(activity_data):
    with TestClient(app) as test_client:
        yield test_client


def test_root_redirects_to_homepage(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_list_activities(client, activity_data):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant(client, activity_data):
    email = "new.student@example.com"

    response = client.post("/activities/Art%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Art Club"}
    assert activity_data["Art Club"]["participants"] == ["student@example.com", email]


def test_signup_rejects_duplicate(client, activity_data):
    email = "student@example.com"

    response = client.post("/activities/Art%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert activity_data["Art Club"]["participants"] == [email]


def test_signup_rejects_unknown_activity(client, activity_data):
    response = client.post(
        "/activities/Missing%20Club/signup", params={"email": "new.student@example.com"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Art Club"]["participants"] == ["student@example.com"]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    response = client.request(method, "/activities/Art%20Club/signup")

    assert response.status_code == 422
    assert activity_data["Art Club"]["participants"] == ["student@example.com"]
