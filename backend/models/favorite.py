from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint
from database import Base
from datetime import datetime

class Favorite(Base):
    """用户收藏的充电站"""
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "station_id", name="uq_user_station"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    station_id = Column(Integer, ForeignKey("stations.id"), index=True)
    create_time = Column(DateTime, default=datetime.now)
