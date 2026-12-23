from app.models.user import User
from app.models.document import Document
from app.security import get_current_user
from tests.conftest import test_app as app

def test_all_documents_of_user(authenticated_client):
    docs = authenticated_client.get(f"/document")

    assert docs.status_code == 200
    assert isinstance(docs.json(),list)

def test_get_empty_document(authenticated_client):
    docs = authenticated_client.get("/document")

    assert docs.status_code == 200
    assert docs.json() == []

def test_get_an_existing_document(authenticated_client, test_document):

    id = test_document.id
    docs = authenticated_client.get(f"/document/{id}")

    assert docs.status_code == 200

    data = docs.json()

    assert data["title"] == "Testing Doc"

def test_get_nonexisting_document(authenticated_client):
    response = authenticated_client.get(f"/document/{9999}")

    assert response.status_code == 404

def test_delete_document(authenticated_client, test_document):
    response = authenticated_client.delete(f"/document/{test_document.id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Document deleted Successfully."

def test_delete_non_existing_document(authenticated_client):
    response = authenticated_client.delete(f"document/{9999}")

    assert response.status_code == 404

def test_access_another_users_document(client, db_session, app, test_user):

    # Create another user
    another_user = User(
        name="Aryan",
        email="aryan@example.com",
        hashed_password="hashed_password"
    )

    db_session.add(another_user)
    db_session.commit()
    db_session.refresh(another_user)

    # Create a document belonging to another user
    doc = Document(
        title="Aryan's Document",
        content=b"Test document content",
        owner_id=another_user.id,
        status="pending"
    )

    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    # Authenticate as the first user
    app.dependency_overrides[get_current_user] = lambda: test_user

    # Try accessing the other user's document
    response = client.get(f"/document/{doc.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."

    app.dependency_overrides.clear()