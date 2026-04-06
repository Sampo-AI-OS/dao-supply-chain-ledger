import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=_now)
    products = relationship("Product", back_populates="owner", cascade="all, delete-orphan")


class Product(Base):
    __tablename__ = "products"

    id = Column(String(36), primary_key=True, default=_uuid, index=True)
    name = Column(String(120), index=True, nullable=False)
    description = Column(String(512), nullable=True)
    origin = Column(String(120), nullable=True)
    category = Column(String(60), nullable=True)
    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)
    events = relationship("Event", back_populates="product", cascade="all, delete-orphan")
    owner = relationship("User", back_populates="products")


class Event(Base):
    __tablename__ = "events"

    id = Column(String(36), primary_key=True, default=_uuid)
    product_id = Column(String(36), ForeignKey("products.id"), nullable=False)
    from_party = Column(String(100), nullable=False)
    to_party = Column(String(100), nullable=False)
    event_type = Column(String(50), default="transfer")
    location = Column(String(120), nullable=True)
    description = Column(String(512), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=_now, index=True)
    blockchain_hash = Column(String(128), nullable=True, index=True)
    blockchain_tx = Column(String(128), nullable=True)
    simulated = Column(Boolean, default=True)
    product = relationship("Product", back_populates="events")
