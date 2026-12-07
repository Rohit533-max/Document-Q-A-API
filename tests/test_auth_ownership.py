
def register_user(client,name, email, password):
    response = client.post(
        "/auth/register",
        json={
            "name" : name,
            "email": email,
            "password": password
        }
    )
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

    assert response.status_code == 201
    return response.json()



def login_user(client, email, password):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    print(f"\nLOGIN: {email}")
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)

    assert response.status_code == 200, response.text

    return response.json()["access_token"]


def test_document_ownership(client):

    # STEP 1: Register Alice
    register_user(
        client,
        "alice",
        "alice@example.com",
        "alice12345"
    )

    # STEP 2: Register Bob
    register_user(
        client,
        "bob",
        "bob@example.com",
        "bob12345"
    )

    # STEP 3: Login Alice
    alice_token = login_user(
        client,
        "alice@example.com",
        "alice12345"
    )

    alice_headers = {
        "Authorization": f"Bearer {alice_token}"
    }

    # STEP 4: Alice creates a document
    create_response = client.post(
        "/document",
        json={
            "title": "Alice private document",
            "content": "This belongs to Alice"
        },
        headers=alice_headers
    )

    assert create_response.status_code == 201

    alice_doc_id = create_response.json()["id"]

    # STEP 5: Alice can see her document
    response = client.get(
        "/document",
        headers=alice_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    # STEP 6: Login Bob
    bob_token = login_user(
        client,
        "bob@example.com",
        "bob12345"
    )

    bob_headers = {
        "Authorization": f"Bearer {bob_token}"
    }

    # STEP 7: Bob sees an empty document list
    response = client.get(
        "/document",
        headers=bob_headers
    )

    assert response.status_code == 200
    assert response.json() == []

    # STEP 8: Bob cannot read Alice's document
    response = client.get(
        f"/document/{alice_doc_id}",
        headers=bob_headers
    )

    assert response.status_code == 404

    # STEP 9: Bob cannot delete Alice's document
    response = client.delete(
        f"/document/{alice_doc_id}",
        headers=bob_headers
    )

    assert response.status_code == 404

    # STEP 10: Alice can STILL access her document
    response = client.get(
        f"/document/{alice_doc_id}",
        headers=alice_headers
    )

    assert response.status_code == 200

    # STEP 11: Unauthenticated users cannot access documents
    response = client.get("/document")

    assert response.status_code == 401

    response = client.post(
        "/document",
        json={
            "title": "Unauthorized document",
            "content": "Should not be created"
        }
    )

    assert response.status_code == 401
