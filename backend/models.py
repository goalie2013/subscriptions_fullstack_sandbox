#### Handle Incoming data (ie Request Body aka Payload)
from pydantic import BaseModel, Field, EmailStr
from uuid import UUID, uuid4
from datetime import datetime


class ItemCreate(BaseModel):
    name: str
    description: str | None = None
    price: float
    renewalDate: datetime

# class Item(BaseModel):
#     id: UUID = Field(default_factory=uuid4)
#     name: str
#     description: str | None = None 
#     price: float
#     renewalDate: datetime
#     logo_url: str | None = None

class Item(ItemCreate):
    id: UUID = Field(default_factory=uuid4)
    logo_url: str | None = None