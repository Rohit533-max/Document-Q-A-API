
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db


# Separate in-memory database for testing
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture()
def client():

    #create database tables
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    #telling api to use the testing database during testing only
    app.dependency_overrides[get_db] = override_get_db

    #creating the Test client
    with TestClient(app) as test_client:
        yield test_client

     #clear() removes all dependency overrides from the FastAPI application.

    #This prevents testing configurations from affecting other tests or application usage.
    app.dependency_overrides.clear()

    # delete the table created
    Base.metadata.drop_all(bind=engine)
