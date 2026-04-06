from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from auth import get_db_dep
from database import get_db
from main import app
from models import Base


SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_supply_chain.db"
engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db_dep] = override_db
app.dependency_overrides[get_db] = override_db


def _login(client: TestClient) -> str:
    response = client.post("/api/v1/auth/token", data={"username": "admin", "password": "change-me"})
    assert response.status_code == 200
    return response.json()["access_token"]


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        from auth import hash_password
        from models import User

        db.add(
            User(
                username="admin",
                email="admin@test.local",
                hashed_password=hash_password("change-me"),
            )
        )
        db.commit()
    finally:
        db.close()


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_product_and_event_flow() -> None:
    client = TestClient(app)
    token = _login(client)
    headers = {"Authorization": f"Bearer {token}"}

    create_product = client.post(
        "/api/v1/products",
        json={
            "name": "Battery Pack",
            "description": "Tracked industrial component",
            "origin": "Oulu",
            "category": "electronics",
        },
        headers=headers,
    )
    assert create_product.status_code == 201
    product_id = create_product.json()["id"]

    create_event = client.post(
        "/api/v1/events",
        json={
            "product_id": product_id,
            "from_party": "Factory A",
            "to_party": "Warehouse B",
            "event_type": "transfer",
            "location": "Oulu",
            "description": "Shipment recorded",
        },
        headers=headers,
    )
    assert create_event.status_code == 201
    assert create_event.json()["blockchain_hash"].startswith("0x")

    get_product = client.get(f"/api/v1/products/{product_id}")
    assert get_product.status_code == 200
    assert len(get_product.json()["events"]) == 1
