from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
from datetime import datetime

class Station(Base):
    __tablename__ = "stations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    address = Column(String(200))
    lng = Column(Float)
    lat = Column(Float)
    open_time = Column(String(50))
    status = Column(Integer, default=1) #1上线 0下线
    create_time = Column(DateTime, default=datetime.now)
