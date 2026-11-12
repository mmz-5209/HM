from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(11), unique=True, index=True, nullable=False)
    # 新增：账号密码登录用（原项目只有手机号验证码登录）
    username = Column(String(50), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=True)
    nickname = Column(String(50))
    avatar = Column(String(255))
    balance = Column(Float, default=0.0)
    # 新增：碳积分
    carbon_points = Column(Integer, default=0)
    create_time = Column(DateTime, default=datetime.now)
    status = Column(Integer, default=1) #1正常 0禁用
