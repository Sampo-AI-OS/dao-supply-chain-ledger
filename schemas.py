from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: str
    username: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    origin: Optional[str] = None
    category: Optional[str] = None


class ProductOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    origin: Optional[str]
    category: Optional[str]
    owner_id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventCreate(BaseModel):
    product_id: str
    from_party: str
    to_party: str
    event_type: str = "transfer"
    location: Optional[str] = None
    description: Optional[str] = None


class EventOut(BaseModel):
    id: str
    product_id: str
    from_party: str
    to_party: str
    event_type: str
    location: Optional[str]
    description: Optional[str]
    timestamp: datetime
    blockchain_hash: Optional[str]
    blockchain_tx: Optional[str]
    simulated: bool

    model_config = ConfigDict(from_attributes=True)


class ProductWithAuditTrail(ProductOut):
    events: List[EventOut] = Field(default_factory=list)


class BlockchainStatus(BaseModel):
    mode: str
    connected: bool
    network: Optional[str]
    provider: Optional[str]
