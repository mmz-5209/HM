from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from database import Base
from datetime import datetime

class FaultTicket(Base):
    __tablename__ = "fault_tickets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    pile_id = Column(Integer, ForeignKey("piles.id"))
    desc = Column(String(500))
    img_url = Column(String(255))
    status = Column(String(20), default="pending") #pending处理中 done已完成
    create_time = Column(DateTime, default=datetime.now)
