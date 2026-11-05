from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base

class Vehicle(Base):
    __tablename__ = "vehicles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plate = Column(String(20))
    car_model = Column(String(50))
    port_type = Column(String(20)) # 快充/慢充
    is_default = Column(Integer, default=0)
