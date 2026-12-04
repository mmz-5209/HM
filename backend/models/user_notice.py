from sqlalchemy import Column, Integer, String, DateTime, SmallInteger, ForeignKey
from database import Base
from datetime import datetime


class UserNotice(Base):
    """用户侧站内通知：订单状态变更 / 客服回复 / 系统消息"""
    __tablename__ = "user_notices"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    # charge 核销开始 / settle 结算完成 / refund 取消退款 / chat 客服回复 / system 系统
    type = Column(String(20), default="system")
    title = Column(String(100))
    content = Column(String(255))
    # 关联订单 id 或会话 id
    ref_id = Column(Integer, nullable=True)
    # order / session
    ref_type = Column(String(20), default="order")
    is_read = Column(SmallInteger, default=0)
    create_time = Column(DateTime, default=datetime.now)
