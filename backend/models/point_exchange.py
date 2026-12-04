from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database import Base
from datetime import datetime


class PointExchange(Base):
    """碳积分兑换记录"""
    __tablename__ = "point_exchanges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    item_code = Column(String(30))          # 兑换项编码
    item_name = Column(String(100))         # 兑换项名称
    cost_points = Column(Integer, default=0)  # 消耗积分
    reward_type = Column(String(20), default="balance")  # balance 抵扣余额 / coupon 优惠券
    reward_value = Column(String(50))       # 兑换所得描述，如 5元、1张
    create_time = Column(DateTime, default=datetime.now)
