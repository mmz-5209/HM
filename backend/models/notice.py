from sqlalchemy import Column, Integer, String, DateTime, SmallInteger
from database import Base
from datetime import datetime


class Notification(Base):
    """管理端站内通知：新订单 / 新工单 / 用户咨询"""
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    # order 新订单 / fault 新工单 / chat 用户咨询
    type = Column(String(20), default="order")
    title = Column(String(100))
    content = Column(String(255))
    # 关联订单号 / 工单号 / 会话 id
    ref_id = Column(Integer, nullable=True)
    is_read = Column(SmallInteger, default=0)
    create_time = Column(DateTime, default=datetime.now)
