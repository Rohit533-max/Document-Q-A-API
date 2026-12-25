import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url

from app.main import app
from app.models.user import User
from app.models.document import Document
from app.database import get_db, Base, database_url
from fastapi.testclient import TestClient
from app.security import get_current_user

test_database = os.getenv("MY_TEST_DATABASE")
if not test_database:
    raise RuntimeError(
        "MY_TEST_DATABASE must point to a dedicated PostgreSQL test database."
    )

test_database_url = make_url(test_database)
if test_database_url.get_backend_name() != "postgresql":
    raise RuntimeError("MY_TEST_DATABASE must use PostgreSQL.")

# The fixtures create and drop every mapped table, so refuse to run against
# the application's configured database.
if (
    test_database_url.host,
    test_database_url.port,
    test_database_url.database,
) == (
    database_url.host,
    database_url.port,
    database_url.database,
):
    raise RuntimeError(
        "MY_TEST_DATABASE must be a separate database from MY_DATABASE."
    )

test_engine = create_engine(test_database_url, pool_pre_ping=True)
test_session = sessionmaker(autoflush=False, autocommit=False, bind=test_engine)

@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def get_testing_db():
        db = test_session()

        try:
            yield db
        finally:
            db.close()

    # during testing to get testing data instead of real so we override the real database
    app.dependency_overrides[get_db] = get_testing_db

    try:
        # creating the test client
        with TestClient(app) as test_client:
            yield test_client
    finally:
        # to clear the previous test dependencies so that,
        # the new one wont access the previous dependency accidently.
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session(client):
    """Provide a session for the PostgreSQL database initialized by client."""
    db = test_session()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def test_user(db_session):
    user = User(
        name = "Rohit",
        email = "test123@example.com",
        hashed_password = "hashed_password"
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user

@pytest.fixture
def test_app():
    return app

@pytest.fixture
def authenticated_client(client, test_user, test_app):
    test_app.dependency_overrides[get_current_user] = lambda: test_user

    yield client

    test_app.dependency_overrides.clear()

@pytest.fixture
def test_document(db_session,test_user):
    doc = Document(
        title = "Testing Doc",
        content = "%PDF 1.4 Data".encode("utf-8"),
        owner_id = test_user.id,
        status = "pending"
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    return doc
