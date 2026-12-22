from app.models.user import User
from pydantic import EmailStr, TypeAdapter
from app.routers.user import password_hash

# user creation 
def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email": "test123@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Rohit"
    assert data["email"] == "test123@example.com"

def test_hashed_password(client,db_session):
    password = "password123"
    response = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email": "test123@example.com",
            "password": "password123"
        }
    )

    assert response.status_code == 201

    data = response.json()
    # check that api dont return hash password and original password
    assert "hashed_password" not in data
    assert "password" not in data

    user = db_session.query(User).filter_by(email = "test123@example.com").one()
    assert user.hashed_password != password
    assert password_hash.verify(password,user.hashed_password)

def test_duplicate_email(client):
    response1 = client.post(
        "/users",
        json={
            "name" : "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )

    assert response1.status_code == 201

    # check with the second user
    response2 = client.post(
        "/users",
        json={
            "name" : "Aryan",
            "email" : "test123@example.com",
            "password" : "Mypass@123789"
        }
    )

    assert response2.status_code == 409

def test_missing_email(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "password" : "password123"
        }
    )

    assert response.status_code == 422

def test_missing_password(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com"
        }
    )

    assert response.status_code == 422

def test_invalid_email(client):
    response = client.post(
        "/users",
        json={
            "name":"Rohit",
            "email":"testexample.com",
            "password": "password123"
        }
    )
    assert response.status_code == 422

def test_password_lenght(client):
    response = client.post(
            "/users",
            json={
                "name":"Rohit",
                "email":"test123@example.com",
                "password":"pas123"
            }
        )
    assert response.status_code == 422

def test_missing_name(client):
    response = client.post(
            "/users",
            json={
                "email":"test123@example.com",
                "password":"pas123"
            }
        )
    assert response.status_code == 422


# Get all users
def test_get_all_users(client):
    response1 = client.post("/users", json={
        "name": "Rohit",
        "email": "test123@example.com",
        "password": "pasword123"
    })

    response2 = client.post("/users", json={
        "name": "Aman",
        "email": "test456@example.com",
        "password": "pas123word"
    })

    response3 = client.post("/users", json={
        "name": "Karan",
        "email": "test789@example.com",
        "password": "pas123wd789"
    })


    response = client.get("/users")

    assert response.status_code == 200
    assert len(response.json()) == 3

def test_empty_user(client):
    response = client.get('/users')

    assert response.status_code == 200
    assert response.json() == []

def test_user_response_structure(client):
    response = client.post(
        "/users",
        json={
            "name":"Rohit",
            "email":"test123@example.com",
            "password":"password1234"
        }
    )
    data = response.json()

    assert "id" in data
    assert "name" in data
    assert "email" in data

    assert "password" not in data
    assert "hashed_password" not in data

    assert isinstance(data["id"], int)
    assert isinstance(data["name"], str)
    assert TypeAdapter(EmailStr).validate_python(data["email"])


# get user by id
def test_get_user_by_id(client, db_session):
    pass