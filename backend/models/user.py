from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(11), unique=True, index=True, nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(255))
    balance = Column(Float, default=0.0)
    create_time = Column(DateTime, default=datetime.now)
    status = Column(Integer, default=1) #1正常 0禁用
