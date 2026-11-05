from sqlalchemy import Column, Integer, Float, String
from database import Base

class RuleConfig(Base):
    __tablename__ = "rule_config"
    id = Column(Integer, primary_key=True, index=True)
    arrive_buffer = Column(Integer, default=15) #提前可核销分钟
    arrive_timeout = Column(Integer, default=10) #到达超时宽限
    leave_buffer = Column(Integer, default=10) #离场缓冲
    occupy_price = Column(Float, default=2.0) #占位费/分钟
    cancel_rate = Column(Float, default=0.1) #取消违约金比例
