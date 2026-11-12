from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from database import Base
from datetime import datetime

class FaultTicket(Base):
    __tablename__ = "fault_tickets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    pile_id = Column(Integer, ForeignKey("piles.id"), nullable=True)
    # 新增：故障类型（设备故障/充电异常/接口损坏/其他）
    type = Column(String(50), default="设备故障")
    desc = Column(String(500))
    img_url = Column(String(255))
    status = Column(String(20), default="pending") #pending待处理 processing处理中 done已完成
    create_time = Column(DateTime, default=datetime.now)
