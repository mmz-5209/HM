from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, comment="用户名")
    phone = Column(String(20), unique=True, index=True, comment="手机号")
    password = Column(String(100), default="", comment="密码")
    nickname = Column(String(50), default="", comment="昵称")
    balance = Column(Float, default=0.0, comment="账户余额")
    carbon_points = Column(Integer, default=0, comment="碳积分")
    car_brand = Column(String(50), default="", comment="车辆品牌")
    plate_number = Column(String(20), default="", comment="车牌号")
    status = Column(Integer, default=1, comment="状态 1正常 0禁用")
    create_time = Column(DateTime, server_default=func.now(), comment="注册时间")
