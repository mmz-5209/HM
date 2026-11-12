from sqlalchemy import Column, Integer, String, DateTime
from database import Base
from datetime import datetime

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True)
    password_hash = Column(String(255))
    role = Column(String(20)) #super/operate/maintain
    status = Column(Integer, default=1)
    create_time = Column(DateTime, default=datetime.now)
