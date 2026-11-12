from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from database import Base
from datetime import datetime

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    pile_id = Column(Integer, ForeignKey("piles.id"))
    pwd = Column(String(6), unique=True, index=True) #6位预约密码
    expect_arrive = Column(DateTime)
    expect_leave = Column(DateTime)
    actual_arrive = Column(DateTime, nullable=True)
    actual_leave = Column(DateTime, nullable=True)
    pre_pay = Column(Float, default=0.0)
    real_cost = Column(Float, default=0.0)
    refund = Column(Float, default=0.0)
    refund_status = Column(String(20), default="no") #no/ok/fail
    status = Column(String(20), default="pending") #pending待核销 charging完成 cancel取消 done完成
    end_type = Column(String(20), nullable=True)
    create_time = Column(DateTime, default=datetime.now)
