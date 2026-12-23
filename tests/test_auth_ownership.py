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

def test_create_user_response_structure(client):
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
def test_get_user_by_id(client):
    response = client.post(
        "/users",
        json={
            "name":"Rohit",
            "email":"test123@example.com",
            "password":"password123"
        }
    )
    assert response.status_code == 201

    id = response.json()["id"]
    user = client.get(f"/users/{id}")

    assert user.status_code == 200

    assert user.json()["id"] == id
    assert user.json()["name"] == response.json()["name"]
    assert user.json()["email"] == response.json()["email"]

def test_invalid_user(client):
    id = 999
    user = client.get(f"/users/{id}")

    assert user.status_code == 404

def test_multiple_users(client):
    rohit = client.post(
        "/users",
        json={
            "name":"Rohit",
            "email":"test123@example.com",
            "password":"password123"
        }
    )

    Aman = client.post(
        "/users",
        json={
            "name":"Aman",
            "email":"test456@example.com",
            "password":"password123"
        }
    )

    Karan = client.post(
        "/users",
        json={
            "name":"karan",
            "email":"test789@example.com",
            "password":"password123"
        }
    )
    id = Karan.json()["id"]
    user = client.get(f"/users/{id}")

    assert id == user.json()["id"]
    assert Karan.json()["name"] == user.json()["name"]
    assert Karan.json()["email"] == user.json()["email"]

def test_get_user_response_structure(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )
    id = response.json()["id"]
    user = client.get(f"/users/{id}")

    data = user.json()

    assert "id" in data
    assert "name" in data
    assert "email" in data

    assert "password" not in data
    assert "hashed_password" not in data

# Update user

def test_update_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )

    id = response.json()["id"]
    updated_data = {
        "name":"Rohit Sharma",
        "email": "rs123@example.com"
    }
    user = client.patch(f"/users/{id}", json = updated_data)
    data = user.json()

    assert user.status_code == 200
    assert data["name"] == "Rohit Sharma"
    assert data["email"] == "rs123@example.com"

def test_update_name(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )
    id = response.json()["id"]
    update_name = {
        "name": "Aryan"
    }
    user = client.patch(f"/users/{id}", json = update_name)
    assert user.status_code == 200

    data = user.json()
    assert data["name"] == "Aryan" 
    assert data["email"] == "test123@example.com"

def test_update_non_existing_user(client):
    update = {
        "name":"testify"
    }
    user = client.patch(f"/users/{999}",json = update)

    assert user.status_code == 404

def test_empty_update_request(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )
    update = {}
    id = response.json()["id"]
    user = client.patch(f"/users/{id}", json = update)
    data = user.json()

    assert data["name"] == "Rohit"
    assert data["email"] == "test123@example.com"

def test_update_response(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )
    id = response.json()["id"]

    update = {
        "name" : "Virat"
    }
    user = client.patch(f"/users/{id}", json = update)
    data =  user.json()

    assert "id" in data
    assert "name" in data
    assert "email" in data
    assert "password" not in data
    assert "hashed_password" not in data

def test_invalid_email(client):
    response = client.post(
        "/users",
        json={
            "name": "Rohit",
            "email" : "test123@example.com",
            "password": "password123"
        }
    )
    id = response.json()["id"]

    update = {
        "email" : "test123.com"
    }
    user = client.patch(f"/users/{id}",json=update)

    assert user.status_code == 422

def test_delete_user(client):
    response = client.post(
        "/users",
        json= {
            "name": "test1",
            "email":"test123@example.com",
            "password":"password123"
        }
    )
    assert response.status_code == 201
    id = response.json()["id"]

    action = client.delete(f"/users/{id}")

    assert action.status_code == 200

def test_deleted_non_existing_user(client):
    response = client.delete(f"/users/{9999}")

    assert response.status_code == 404