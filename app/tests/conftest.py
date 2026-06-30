import os
os.environ["DATABASE_URL"] = "sqlite:///./test_claims.db"
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import Base
from app.db.session import engine, SessionLocal
from app.seed.demo_data import seed

@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed()
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def token(client):
    res = client.post("/api/v1/auth/login", json={"email":"processor@claims.demo","password":"StrongPass123!"})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]

@pytest.fixture
def auth(token):
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
