from pydantic import BaseModel
from datetime import datetime

class UserLogin(BaseModel):
    phone: str
    code: str

class UserInfo(BaseModel):
    id: int
    phone: str
    nickname: str | None = None
    balance: float
    class Config:
        orm_mode = True

class UserUpdate(BaseModel):
    nickname: str | None = None
