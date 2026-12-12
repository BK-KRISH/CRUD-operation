import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDENT_DB_PATH", str(tmp_path / "test_students.db"))
    with TestClient(app) as test_client:
        yield test_client


def test_page_routes_and_static_assets(client: TestClient):
    for route in ["/", "/directory", "/add", "/courses"]:
        res = client.get(route)
        assert res.status_code == 200
        assert "EduFlow" in res.text

    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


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

    # Read all & single
    list_res = client.get("/students")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    single_res = client.get(f"/students/{student_id}")
    assert single_res.status_code == 200
    assert single_res.json()["name"] == "Aarav"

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
    assert client.get("/students/999").status_code == 404
    assert client.delete("/students/999").status_code == 404
