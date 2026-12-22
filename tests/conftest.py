from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.main import app
from app.database import get_db, Base
from fastapi.testclient import TestClient

# in memory testing database
DATABASE = "sqlite://"

test_engine = create_engine(DATABASE,
                            connect_args={"check_same_thread":False},
                            poolclass=StaticPool)
# static pool creates a one shared connection between both test and main database rather than creating separate connections.
test_session = sessionmaker(autoflush=False,autocommit = False, bind=test_engine)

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
    """Provide a session for the in-memory database initialized by client."""
    db = test_session()
    try:
        yield db
    finally:
        db.close()


