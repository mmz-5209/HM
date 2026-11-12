from sqlalchemy import Column, String
from database import Base

class SystemConfig(Base):
    """系统设置键值表（管理端系统设置页）"""
    __tablename__ = "system_config"

    key = Column(String(50), primary_key=True)
    value = Column(String(200))
