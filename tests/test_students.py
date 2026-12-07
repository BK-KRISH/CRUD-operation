import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDENT_DB_PATH", str(tmp_path / "test_students.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_frontend_route(client: TestClient):
    res = client.get("/")
    assert res.status_code == 200
    assert "Student Management App" in res.text


def test_crud_operations(client: TestClient):
    # Create
    res = client.post(
        "/students",
        json={"name": "Aarav", "email": "aarav@example.com", "course": "CS", "age": 20},
    )
    assert res.status_code == 201
    student = res.json()
    student_id = student["id"]
    assert student["name"] == "Aarav"

    # Read
    list_res = client.get("/students")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    # Update
    update_res = client.put(
        f"/students/{student_id}",
        json={"name": "Aarav Sharma", "email": "aarav@example.com", "course": "AI", "age": 21},
    )
    assert update_res.status_code == 200
    assert update_res.json()["name"] == "Aarav Sharma"
    assert update_res.json()["course"] == "AI"

    # Delete
    del_res = client.delete(f"/students/{student_id}")
    assert del_res.status_code == 200
    assert client.get("/students").json() == []


def test_missing_student_returns_404(client: TestClient):
    res = client.delete("/students/999")
    assert res.status_code == 404
