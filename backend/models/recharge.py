from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from database import Base
from datetime import datetime

class RechargeRecord(Base):
    """账户充值流水（管理端财务页要用）"""
    __tablename__ = "recharges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    amount = Column(Float, default=0.0)
    pay_type = Column(String(20), default="微信支付")
    status = Column(String(20), default="ok")  # ok 成功 / fail 失败
    create_time = Column(DateTime, default=datetime.now)
