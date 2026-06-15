import pytest


@pytest.fixture
def test_task(client, auth_headers, api_prefix):
    response = client.post(
        f"{api_prefix}/tasks/",
        json={"title": "Test Task", "description": "Test Description"},
        headers=auth_headers,
    )
    assert response.status_code == 201, response.json()
    return response.json()["data"]


def test_create_task(client, auth_headers, api_prefix):
    response = client.post(
        f"{api_prefix}/tasks/",
        json={"title": "Test Task", "description": "Test Description"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Task created successfully"
    assert data["data"]["title"] == "Test Task"
    assert data["data"]["description"] == "Test Description"
    assert data["data"]["completed"] is False
    assert "id" in data["data"]
    assert "created_at" in data["data"]
    assert "updated_at" in data["data"]


def test_get_task(client, api_prefix, auth_headers, test_task):
    response = client.get(
        f"{api_prefix}/tasks/{test_task['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Task fetched successfully"
    assert data["data"]["id"] == test_task["id"]


def test_get_tasks(client, api_prefix, auth_headers, test_task):
    response = client.get(
        f"{api_prefix}/tasks?page=1&limit=10",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Tasks fetched successfully"
    assert len(data["data"]) > 0


def test_update_task(client, api_prefix, auth_headers, test_task):
    response = client.patch(
        f"{api_prefix}/tasks/{test_task['id']}",
        json={"title": "Updated Task", "description": "Updated Description"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "Task updated successfully"
    assert data["data"]["title"] == "Updated Task"
    assert data["data"]["description"] == "Updated Description"


def test_delete_task(client, api_prefix, auth_headers, test_task):
    response = client.delete(
        f"{api_prefix}/tasks/{test_task['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Task deleted successfully"
