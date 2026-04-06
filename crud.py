from typing import List, Optional

from sqlalchemy.orm import Session

from models import Event, Product
from schemas import EventCreate, ProductCreate


def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> List[Product]:
    return db.query(Product).order_by(Product.created_at.desc()).offset(skip).limit(limit).all()


def get_product_by_id(db: Session, product_id: str) -> Optional[Product]:
    return db.query(Product).filter_by(id=product_id).first()


def create_product(db: Session, product: ProductCreate, owner_id: str) -> Product:
    db_product = Product(**product.model_dump(), owner_id=owner_id)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def create_event(
    db: Session,
    event: EventCreate,
    blockchain_hash: str,
    simulated: bool,
    tx: Optional[str] = None,
) -> Event:
    db_event = Event(
        **event.model_dump(),
        blockchain_hash=blockchain_hash,
        blockchain_tx=tx,
        simulated=simulated,
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


def get_event_by_id(db: Session, event_id: str) -> Optional[Event]:
    return db.query(Event).filter_by(id=event_id).first()


def total_events(db: Session) -> int:
    return db.query(Event).count()


def total_products(db: Session) -> int:
    return db.query(Product).count()
