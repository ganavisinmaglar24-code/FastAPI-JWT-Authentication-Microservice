from fastapi.testclient import TestClient
from app.main import app
import uuid


client = TestClient(app)


def test_user_registration_and_login():
    unique_id = uuid.uuid4().hex[:8]

    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Test@12345"

    # Test registration
    register_response = client.post(
        "/register",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )

    assert register_response.status_code == 200

    # Test login
    login_response = client.post(
        "/login",
        json={
            "username": username,
            "password": password
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Test creating a note
    create_response = client.post(
        "/notes",
        json={
            "title": "Test Note",
            "description": "Testing automated CRUD operations"
        },
        headers=headers
    )

    assert create_response.status_code == 200

    note_id = create_response.json()["id"]

    # Test viewing all notes
    get_response = client.get(
        "/notes",
        headers=headers
    )

    assert get_response.status_code == 200

    # Test retrieving one note
    single_response = client.get(
        f"/notes/{note_id}",
        headers=headers
    )

    assert single_response.status_code == 200

    # Test updating the note
    update_response = client.put(
        f"/notes/{note_id}",
        json={
            "title": "Updated Test Note",
            "description": "Note successfully updated"
        },
        headers=headers
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated Test Note"

    # Test deleting the note
    delete_response = client.delete(
        f"/notes/{note_id}",
        headers=headers
    )

    assert delete_response.status_code == 200
def test_unauthorized_access():
    response = client.get("/notes")

    assert response.status_code == 401
    
def test_invalid_login():
    response = client.post(
        "/login",
        json={
            "username": "testuser",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_duplicate_registration():
    unique_id = uuid.uuid4().hex[:8]
    username = f"duplicate_{unique_id}"
    email = f"{username}@example.com"

    user_data = {
        "username": username,
        "email": email,
        "password": "Test@12345"
    }

    first_response = client.post("/register", json=user_data)
    second_response = client.post("/register", json=user_data)

    assert first_response.status_code == 200
    assert second_response.status_code == 400
