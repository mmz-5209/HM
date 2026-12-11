from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class Pile(Base):
    __tablename__ = "piles"
    id = Column(Integer, primary_key=True, index=True)
    station_id = Column(Integer, ForeignKey("stations.id"))
    device_no = Column(String(50), unique=True)
    pile_type = Column(String(20)) #快充/慢充
    power = Column(Float)
    price = Column(Float) #单价
    status = Column(Integer, default=0) #0空闲 1充电中 2故障 3离线 4已预约（已被他人预约锁定）
