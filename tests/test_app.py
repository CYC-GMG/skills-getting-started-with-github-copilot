from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activities_state(monkeypatch):
    state = deepcopy(app_module.activities)
    monkeypatch.setattr(app_module, "activities", state)
    return state


@pytest.fixture
def client():
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_activity_data(client, activities_state):
    # Arrange
    expected_activities = deepcopy(activities_state)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client, activities_state):
    # Arrange
    activity_name = "Chess Club"
    email = "new.student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in activities_state[activity_name]["participants"]


def test_signup_returns_404_for_unknown_activity(client, activities_state):
    # Arrange
    activity_name = "Unknown Activity"
    email = "new.student@mergington.edu"
    expected_activities = deepcopy(activities_state)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities_state == expected_activities


def test_signup_returns_400_for_duplicate_participant(client, activities_state):
    # Arrange
    activity_name = "Chess Club"
    email = activities_state[activity_name]["participants"][0]
    expected_participants = deepcopy(activities_state[activity_name]["participants"])

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities_state[activity_name]["participants"] == expected_participants


def test_remove_participant_removes_signup(client, activities_state):
    # Arrange
    activity_name = "Chess Club"
    email = activities_state[activity_name]["participants"][0]

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Removed {email} from {activity_name}"}
    assert email not in activities_state[activity_name]["participants"]


def test_remove_participant_returns_404_for_unknown_activity(client, activities_state):
    # Arrange
    activity_name = "Unknown Activity"
    email = "student@mergington.edu"
    expected_activities = deepcopy(activities_state)

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities_state == expected_activities


def test_remove_participant_returns_404_if_not_signed_up(client, activities_state):
    # Arrange
    activity_name = "Chess Club"
    email = "not.signed.up@mergington.edu"
    expected_participants = deepcopy(activities_state[activity_name]["participants"])

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activities_state[activity_name]["participants"] == expected_participants