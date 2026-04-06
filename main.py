import os
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import crud
from auth import create_access_token, get_current_user, get_db_dep, hash_password, verify_password
from blockchain import blockchain_service
from database import init_db
from models import Product, User
from schemas import BlockchainStatus, EventCreate, EventOut, ProductCreate, ProductOut, ProductWithAuditTrail, TokenResponse

API = "/api/v1"
DAO_HUB_URL = os.getenv("DAO_HUB_URL", "http://host.docker.internal:8000/api/v1")
DAO_NODE_ID = os.getenv("DAO_NODE_ID", "")


async def push_telemetry(key: str, value: float, unit: str = "") -> None:
    if not DAO_NODE_ID:
        return
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            await client.post(
                f"{DAO_HUB_URL}/ecosystem/nodes/{DAO_NODE_ID}/metrics",
                json={"key": key, "value": value, "unit": unit},
            )
    except Exception:
        pass


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        if not db.query(User).filter_by(username="admin").first():
            db.add(
                User(
                    username="admin",
                    email="admin@supplychain.local",
                    hashed_password=hash_password(os.getenv("ADMIN_PASSWORD", "change-me")),
                )
            )
            db.commit()
    finally:
        db.close()
    yield


app = FastAPI(
    title="DAO Supply Chain Ledger",
    description="Auditable supply-chain product tracking with optional blockchain anchoring.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/")
def root() -> dict:
    return {
        "service": "dao-supply-chain-ledger",
        "role": "Supply Chain Audit Ledger node",
        "docs": "/docs",
    }


@app.post(f"{API}/auth/token", response_model=TokenResponse, tags=["auth"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db_dep)) -> dict:
    user = db.query(User).filter_by(username=form.username, is_active=True).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"access_token": create_access_token({"sub": user.username})}


@app.get(f"{API}/products", response_model=list[ProductOut], tags=["products"])
def list_products(skip: int = 0, limit: int = 50, db: Session = Depends(get_db_dep)):
    return crud.get_all_products(db, skip, limit)


@app.post(f"{API}/products", response_model=ProductOut, status_code=201, tags=["products"])
def create_product(body: ProductCreate, db: Session = Depends(get_db_dep), _me: User = Depends(get_current_user)):
    return crud.create_product(db, body, _me.id)


@app.get(f"{API}/products/{{product_id}}", response_model=ProductWithAuditTrail, tags=["products"])
def get_product(product_id: str, db: Session = Depends(get_db_dep)):
    product = crud.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post(f"{API}/events", response_model=EventOut, status_code=201, tags=["audit"])
async def record_event(body: EventCreate, db: Session = Depends(get_db_dep), _me: User = Depends(get_current_user)):
    product = crud.get_product_by_id(db, body.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    event_seed = f"{body.product_id}-{body.from_party}-{body.to_party}-{body.event_type}"
    blockchain_hash, simulated = blockchain_service.record_event(event_seed, body.product_id)
    event = crud.create_event(db, body, blockchain_hash=blockchain_hash, simulated=simulated)

    await push_telemetry("events_total", float(crud.total_events(db)), "count")
    await push_telemetry("blockchain_mode", 0.0 if simulated else 1.0, "live=1")
    return event


@app.get(f"{API}/events/{{event_id}}", response_model=EventOut, tags=["audit"])
def get_event(event_id: str, db: Session = Depends(get_db_dep)):
    event = crud.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@app.get(f"{API}/blockchain/status", response_model=BlockchainStatus, tags=["blockchain"])
def blockchain_status():
    return blockchain_service.status()


@app.get("/health", tags=["system"])
async def health(db: Session = Depends(get_db_dep)) -> dict:
    events = crud.total_events(db)
    products = crud.total_products(db)
    await push_telemetry("products_tracked", float(products), "count")
    return {
        "status": "ok",
        "service": "dao-supply-chain-ledger",
        "version": "1.0.0",
        "blockchain_mode": blockchain_service.mode,
        "products": products,
        "events": events,
    }
