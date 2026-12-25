from io import BytesIO

from pypdf import PdfWriter
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi.testclient import TestClient

from app.models.user import User
from app.models.document import Document
from app.database import get_db
from app.main import app
from app.security import get_current_user


def make_pdf():
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    pdf = BytesIO()
    writer.write(pdf)
    return pdf.getvalue()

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

def test_access_another_users_document(client, db_session, test_app, test_user):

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
    test_app.dependency_overrides[get_current_user] = lambda: test_user

    # Try accessing the other user's document
    response = client.get(f"/document/{doc.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."

    test_app.dependency_overrides.clear()


def test_delete_document_rolls_back_when_commit_fails(
    authenticated_client, db_session, test_document, monkeypatch
):
    def fail_commit(self):
        raise SQLAlchemyError("simulated database failure")

    monkeypatch.setattr(Session, "commit", fail_commit)

    response = authenticated_client.delete(f"/document/{test_document.id}")

    assert response.status_code == 500
    assert response.json()["detail"] == "Something went wrong."
    assert db_session.query(Document).filter_by(id=test_document.id).one_or_none() is not None


def test_upload_returns_server_error_for_unexpected_database_error(monkeypatch):
    class FailingSession:
        def add(self, instance):
            raise RuntimeError("simulated unexpected database error")

        def rollback(self):
            pass

    def get_failing_db():
        yield FailingSession()

    monkeypatch.setitem(app.dependency_overrides, get_db, get_failing_db)
    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: User(id=1, name="Test", email="test@example.com", hashed_password="unused"),
    )

    with TestClient(app) as client:
        response = client.post(
            "/document/upload",
            data={"title": "Test PDF"},
            files={"file": ("test.pdf", make_pdf(), "application/pdf")},
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Something went wrong while uploading the document."
